import os
import json
from typing import Dict, List

import numpy as np
import pandas as pd
import joblib


# 输入数据（已包含全部特征：tfidf、bge 和 STF）
TEST_CSV = r"data/test_fullrepo_candidates_bge_stf.csv"

# 模型位置（优先使用排序模型）
MODELS_DIR = r"model/models"

# 输出
RESULTS_DIR = r"results"
os.makedirs(RESULTS_DIR, exist_ok=True)
OUT_SUMMARY = os.path.join(RESULTS_DIR, "test_model_ranking_stf.json")
OUT_TOPN = os.path.join(RESULTS_DIR, "test_model_top10_stf.csv")

# 评估K
K_LIST = [1, 3, 5, 10, 20, 50, 100, 150, 200]

# 可选：两阶段检索参数（先粗召回再精排）
USE_PREFILTER = False
PREFILTER_TOPN = 500

# 粗召回融合分数 = w1*bge_file_mean + w2*tfidf + w3*log1p(mod)
W_FUSION_BGE = 0.6
W_FUSION_TFIDF = 0.3
W_FUSION_MOD = 0.1

# 可选：对最终分数进行融合（模型分数 + 粗排融合分数），使用 RRF（Reciprocal Rank Fusion）
USE_SCORE_BLEND = True
RRF_K = 60  # RRF 平滑常数，常见取值 60


def load_best_model():
    """优先加载包含STF特征的排序模型，其次加载普通排序模型，最后加载分类基线模型。返回 (model, model_type)。"""
    # STF排序模型（优先）
    lgb_stf_path = os.path.join(MODELS_DIR, "lightgbm_ranker_stf.pkl")
    xgb_stf_path = os.path.join(MODELS_DIR, "xgboost_ranker_stf.pkl")
    if os.path.exists(lgb_stf_path):
        return joblib.load(lgb_stf_path), "lgb_ranker_stf"
    if os.path.exists(xgb_stf_path):
        return joblib.load(xgb_stf_path), "xgb_ranker_stf"
    
    # 普通排序模型
    lgb_path = os.path.join(MODELS_DIR, "lightgbm_ranker.pkl")
    xgb_rank_path = os.path.join(MODELS_DIR, "xgboost_ranker.pkl")
    if os.path.exists(lgb_path):
        return joblib.load(lgb_path), "lgb_ranker"
    if os.path.exists(xgb_rank_path):
        return joblib.load(xgb_rank_path), "xgb_ranker"

    # 分类模型（按优先级）
    for name in ["logistic_regression.pkl", "xgboost.pkl", "random_forest.pkl", "svm.pkl"]:
        p = os.path.join(MODELS_DIR, name)
        if os.path.exists(p):
            return joblib.load(p), name.replace('.pkl', '')

    raise FileNotFoundError("未在 model/models 下找到可用模型。")


def prepare_features(df: pd.DataFrame, model_type: str):
    """准备特征，支持STF特征和普通特征"""
    # 基础特征（4个）
    basic_features = [
        'modification_count', 
        'tfidf_score',
        'bge_similarity_max_chunk', 
        'bge_similarity_file_mean'
    ]
    
    # STF特征（20个）
    stf_features = [
        'stf_has_unary_op',
        'stf_has_binary_op',
        'stf_has_reduction_op',
        'stf_has_parentheses',
        'stf_has_nested_expr',
        'stf_has_bit_select',
        'stf_has_part_select',
        'stf_has_zero_width',
        'stf_has_signed',
        'stf_has_cast',
        'stf_has_assign',
        'stf_has_always',
        'stf_has_always_comb',
        'stf_has_initial',
        'stf_has_generate',
        'stf_has_param',
        'stf_has_function',
        'stf_has_task',
        'stf_expr_op_count',
        'stf_testcase_lines'
    ]
    
    data = df.copy()
    
    # 判断是否使用STF特征（根据模型类型或数据中是否存在STF特征）
    use_stf = model_type.endswith('_stf') or all(f in df.columns for f in stf_features)
    
    if use_stf:
        # 使用STF特征
        feature_cols = basic_features + stf_features
        # 检查STF特征是否存在
        missing_stf = [f for f in stf_features if f not in df.columns]
        if missing_stf:
            raise ValueError(f"模型需要STF特征，但数据中缺少: {missing_stf}")
    else:
        # 不使用STF特征（兼容旧模型）
        feature_cols = basic_features
    
    # 对数变换修改次数
    data['modification_count'] = np.log1p(data['modification_count'].astype(float))
    
    # 添加组合特征：BGE mean + α * max（与训练保持一致）
    data['bge_combo'] = data['bge_similarity_file_mean'] + 0.5 * data['bge_similarity_max_chunk']
    
    # 最终特征列表（包含组合特征）
    final_feature_cols = feature_cols + ['bge_combo']
    
    # 提取特征值
    X = data[final_feature_cols].values.astype(float)

    # SVM 分类模型在训练时使用了 scaler.pkl
    if model_type == 'svm':
        scaler_path = os.path.join(MODELS_DIR, 'scaler.pkl')
        if os.path.exists(scaler_path):
            scaler = joblib.load(scaler_path)
            X = scaler.transform(X)
    
    return X


def predict_scores(model, model_type: str, X: np.ndarray) -> np.ndarray:
    # 排序模型：直接 predict 得分
    if model_type in ("lgb_ranker", "xgb_ranker", "lgb_ranker_stf", "xgb_ranker_stf"):
        scores = model.predict(X)
        return np.asarray(scores, dtype=float)

    # 分类模型：用概率作为排序分数
    if hasattr(model, 'predict_proba'):
        proba = model.predict_proba(X)
        return np.asarray(proba[:, 1], dtype=float)

    # 兜底：使用 decision_function 或 predict
    if hasattr(model, 'decision_function'):
        s = model.decision_function(X)
        return np.asarray(s, dtype=float)
    pred = model.predict(X)
    return np.asarray(pred, dtype=float)


def fusion_score(df: pd.DataFrame) -> np.ndarray:
    mod_log = np.log1p(df['modification_count'].astype(float).values)
    tfidf = df['tfidf_score'].astype(float).values
    bge_mean = df['bge_similarity_file_mean'].astype(float).values
    return (W_FUSION_BGE * bge_mean + W_FUSION_TFIDF * tfidf + W_FUSION_MOD * mod_log).astype(float)


def reciprocal_rank_fusion_per_bug(df: pd.DataFrame, model_scores: np.ndarray, fusion_scores: np.ndarray, k: int = RRF_K) -> np.ndarray:
    # 逐 bug 进行 RRF 融合，返回与 df 行对齐的最终分数
    final = np.zeros(len(df), dtype=float)
    for bug_id, g in df.groupby('bug_id'):
        idx = g.index.values
        # 模型分数排名（分数高排前）
        order_model = np.argsort(-model_scores[idx])
        ranks_model = np.empty_like(order_model)
        ranks_model[order_model] = np.arange(1, len(idx) + 1)

        # 融合分数排名
        order_fusion = np.argsort(-fusion_scores[idx])
        ranks_fusion = np.empty_like(order_fusion)
        ranks_fusion[order_fusion] = np.arange(1, len(idx) + 1)

        # RRF: sum(1 / (k + rank))
        rrf = 1.0 / (k + ranks_model) + 1.0 / (k + ranks_fusion)
        final[idx] = rrf.astype(float)
    return final


def evaluate_topk(df: pd.DataFrame, scores: np.ndarray) -> Dict:
    grouped = df.groupby('bug_id')
    hit_at = {k: 0 for k in K_LIST}
    mrr_list: List[float] = []
    ndcg_list: List[float] = []
    total_bugs = 0

    def _ndcg_at_k(rel: List[int], k: int) -> float:
        rel_k = rel[:k]
        dcg = sum(r / np.log2(i + 2) for i, r in enumerate(rel_k))
        ideal = sorted(rel_k, reverse=True)
        idcg = sum(r / np.log2(i + 2) for i, r in enumerate(ideal))
        return (dcg / idcg) if idcg > 0 else 0.0

    for bug_id, group in grouped:
        total_bugs += 1

        # 排序
        g = group.copy()
        g['pred_score'] = scores[g.index]
        g = g.sort_values('pred_score', ascending=False)

        # 相关性
        rel = [1 if v else 0 for v in g['is_true_file'].tolist()]

        # Hit@K
        for k in K_LIST:
            if any(rel[:k]):
                hit_at[k] += 1

        # MRR
        mrr = 0.0
        for i, r in enumerate(rel):
            if r == 1:
                mrr = 1.0 / (i + 1)
                break
        mrr_list.append(mrr)

        # NDCG@10
        ndcg_list.append(_ndcg_at_k(rel, k=10))

    summary = {
        'total_bugs': int(total_bugs),
        'hit_counts': {k: int(v) for k, v in hit_at.items()},
        'hit_at_ratios': {k: (hit_at[k] / total_bugs) if total_bugs else 0.0 for k in K_LIST},
        'mrr': float(np.mean(mrr_list)) if mrr_list else 0.0,
        'ndcg@10': float(np.mean(ndcg_list)) if ndcg_list else 0.0,
    }
    return summary


def main():
    if not os.path.exists(TEST_CSV):
        raise FileNotFoundError(f"未找到测试集CSV: {TEST_CSV}")

    df = pd.read_csv(TEST_CSV)
    
    # 必需的基础列
    needed_basic = {'bug_id', 'file_name', 'is_true_file', 'modification_count',
                    'tfidf_score', 'bge_similarity_max_chunk', 'bge_similarity_file_mean'}
    
    # STF特征列（可选，如果数据中有则使用）
    stf_cols = [
        'stf_has_unary_op', 'stf_has_binary_op', 'stf_has_reduction_op',
        'stf_has_parentheses', 'stf_has_nested_expr', 'stf_has_bit_select',
        'stf_has_part_select', 'stf_has_zero_width', 'stf_has_signed',
        'stf_has_cast', 'stf_has_assign', 'stf_has_always', 'stf_has_always_comb',
        'stf_has_initial', 'stf_has_generate', 'stf_has_param', 'stf_has_function',
        'stf_has_task', 'stf_expr_op_count', 'stf_testcase_lines'
    ]
    
    # 检查基础列
    if not needed_basic.issubset(df.columns):
        missing = needed_basic - set(df.columns)
        raise ValueError(f"测试CSV缺少必需列: {missing}")
    
    # 检查STF特征（如果存在部分则提示）
    has_stf = any(col in df.columns for col in stf_cols)
    if has_stf:
        missing_stf = [col for col in stf_cols if col not in df.columns]
        if missing_stf:
            print(f"警告: 数据中缺少部分STF特征: {missing_stf}")
    else:
        print("警告: 数据中未找到STF特征，将使用基础特征进行评估")

    model, model_type = load_best_model()
    print(f"加载模型: {model_type}")
    
    # 两阶段：先粗召回
    if USE_PREFILTER:
        df = df.copy()
        df['fusion_score'] = fusion_score(df)
        keep_indices = []
        for bug_id, g in df.groupby('bug_id'):
            sel = g.sort_values('fusion_score', ascending=False).head(PREFILTER_TOPN).index.tolist()
            keep_indices.extend(sel)
        keep_set = set(keep_indices)
        df = df.loc[sorted(keep_set)].reset_index(drop=True)

    X = prepare_features(df, model_type)
    print(f"特征维度: {X.shape[1]}")
    scores = predict_scores(model, model_type, X)

    # 分数融合（可选）：将模型分数与粗排融合分数用 RRF 融合
    if USE_SCORE_BLEND:
        f_scores = fusion_score(df)
        scores = reciprocal_rank_fusion_per_bug(df, scores, f_scores, k=RRF_K)

    # 评估
    summary = evaluate_topk(df, scores)
    summary.update({
        'model_type': model_type,
        'models_dir': MODELS_DIR,
        'K_LIST': K_LIST,
        'use_prefilter': USE_PREFILTER,
        'prefilter_topn': PREFILTER_TOPN,
        'fusion_weights': {
            'bge_file_mean': W_FUSION_BGE,
            'tfidf': W_FUSION_TFIDF,
            'log1p_mod': W_FUSION_MOD,
        },
        'has_stf_features': has_stf,
        'feature_count': int(X.shape[1])
    })

    # 保存明细Top-10
    grouped = df.copy()
    grouped['pred_score'] = scores
    rows: List[Dict] = []
    for bug_id, g in grouped.groupby('bug_id'):
        g = g.sort_values('pred_score', ascending=False).head(10)
        for _, r in g.iterrows():
            row_dict = {
                'bug_id': r['bug_id'],
                'file_name': r['file_name'],
                'is_true_file': bool(r['is_true_file']),
                'pred_score': float(r['pred_score']),
                'modification_count': int(r['modification_count']),
                'tfidf_score': float(r['tfidf_score']),
                'bge_similarity_max_chunk': float(r['bge_similarity_max_chunk']),
                'bge_similarity_file_mean': float(r['bge_similarity_file_mean']),
            }
            # 如果存在STF特征，也保存部分关键STF特征
            if has_stf:
                for stf_col in ['stf_expr_op_count', 'stf_testcase_lines', 'stf_has_always', 'stf_has_function']:
                    if stf_col in r:
                        row_dict[stf_col] = float(r[stf_col]) if pd.notna(r[stf_col]) else 0.0
            rows.append(row_dict)

    pd.DataFrame(rows).to_csv(OUT_TOPN, index=False, encoding='utf-8-sig')
    with open(OUT_SUMMARY, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("评估完成。")
    print("Top-10 文件: ", OUT_TOPN)
    print("汇总指标: ", OUT_SUMMARY)
    print(f"使用模型: {model_type}")
    print(f"特征数量: {X.shape[1]}")


if __name__ == '__main__':
    main()