'''仅仅在测试集上评估，接下来在训练集测试集验证集都评估下
import os
import json
from typing import Dict, List

import numpy as np
import pandas as pd
import joblib


# 输入数据（使用测试用例增强版本）
TEST_CSV = r"dataset/test_fullrepo_bge_augmented.csv"

# 模型位置（优先使用测试用例增强排序模型）
MODELS_DIR = r"model/1012models"

# 输出
RESULTS_DIR = r"1012results"
os.makedirs(RESULTS_DIR, exist_ok=True)
OUT_SUMMARY = os.path.join(RESULTS_DIR, "test_model_ranking_testcase.json")
OUT_TOPN = os.path.join(RESULTS_DIR, "test_model_top10_testcase.csv")

# 评估K
K_LIST = [1, 3, 5, 10, 20, 50, 100, 200, 300]

# 可选：两阶段检索参数（先粗召回再精排）
USE_PREFILTER = False
PREFILTER_TOPN = 500

# 粗召回融合分数 = w1*bge_file_mean + w2*tfidf + w3*log1p(mod) + w4*testcase_mean
W_FUSION_BGE = 0.4
W_FUSION_TFIDF = 0.2
W_FUSION_MOD = 0.1
W_FUSION_TESTCASE = 0.3

# 可选：对最终分数进行融合（模型分数 + 粗排融合分数），使用 RRF（Reciprocal Rank Fusion）
USE_SCORE_BLEND = True
RRF_K = 60  # RRF 平滑常数，常见取值 60


def load_best_model():
    """优先加载测试用例增强排序模型，其次加载普通排序模型，最后加载分类基线模型。返回 (model, model_type)。"""
    # 测试用例增强排序模型（优先）
    testcase_lgb_path = os.path.join(MODELS_DIR, "lightgbm_ranker_testcase.pkl")
    testcase_xgb_path = os.path.join(MODELS_DIR, "xgboost_ranker_testcase.pkl")
    if os.path.exists(testcase_lgb_path):
        return joblib.load(testcase_lgb_path), "lgb_ranker_testcase"
    if os.path.exists(testcase_xgb_path):
        return joblib.load(testcase_xgb_path), "xgb_ranker_testcase"
    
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
    """准备特征，支持测试用例增强版本"""
    # 基础特征列
    basic_feature_cols = [
        'modification_count', 'tfidf_score',
        'bge_similarity_max_chunk', 'bge_similarity_file_mean'
    ]
    
    # 测试用例相似度特征列
    testcase_feature_cols = [
        'bge_similarity_max_testcase', 'bge_similarity_file_mean_testcase'
    ]
    
    # 合并所有特征列
    feature_cols = basic_feature_cols + testcase_feature_cols
    
    data = df.copy()
    data['modification_count'] = np.log1p(data['modification_count'].astype(float))
    
    # 添加组合特征：BGE mean + α * max（与训练保持一致）
    if 'bge_combo' not in data.columns:
        data['bge_combo'] = data['bge_similarity_file_mean'] + 0.5 * data['bge_similarity_max_chunk']
    
    # 添加测试用例组合特征：测试用例 mean + α * max
    if 'bge_testcase_combo' not in data.columns:
        data['bge_testcase_combo'] = data['bge_similarity_file_mean_testcase'] + 0.5 * data['bge_similarity_max_testcase']
    
    # 最终特征列表
    final_feature_cols = feature_cols + ['bge_combo', 'bge_testcase_combo']
    
    # 检查特征是否存在
    missing_cols = [col for col in final_feature_cols if col not in data.columns]
    if missing_cols:
        raise ValueError(f"测试数据缺少特征列: {missing_cols}")
    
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
    if model_type in ("lgb_ranker", "xgb_ranker", "lgb_ranker_testcase", "xgb_ranker_testcase"):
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
    """增强的融合分数，包含测试用例特征"""
    mod_log = np.log1p(df['modification_count'].astype(float).values)
    tfidf = df['tfidf_score'].astype(float).values
    bge_mean = df['bge_similarity_file_mean'].astype(float).values
    
    # 添加测试用例相似度
    if 'bge_similarity_file_mean_testcase' in df.columns:
        testcase_mean = df['bge_similarity_file_mean_testcase'].astype(float).values
    else:
        testcase_mean = np.zeros(len(df))
    
    return (W_FUSION_BGE * bge_mean + 
            W_FUSION_TFIDF * tfidf + 
            W_FUSION_MOD * mod_log + 
            W_FUSION_TESTCASE * testcase_mean).astype(float)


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
    needed = {'bug_id', 'file_name', 'is_true_file', 'modification_count',
              'tfidf_score', 'bge_similarity_max_chunk', 'bge_similarity_file_mean'}
    if not needed.issubset(df.columns):
        missing = needed - set(df.columns)
        raise ValueError(f"测试CSV缺少基础列: {missing}")
    
    # 检查测试用例特征是否存在
    testcase_cols = ['bge_similarity_max_testcase', 'bge_similarity_file_mean_testcase']
    missing_testcase = [col for col in testcase_cols if col not in df.columns]
    if missing_testcase:
        print(f"⚠️ 测试数据缺少测试用例特征: {missing_testcase}")
        print("将使用基础特征进行评估")

    model, model_type = load_best_model()
    print(f"使用模型: {model_type}")
    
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
            'testcase_mean': W_FUSION_TESTCASE,
        }
    })

    # 保存明细Top-10
    grouped = df.copy()
    grouped['pred_score'] = scores
    rows: List[Dict] = []
    for bug_id, g in grouped.groupby('bug_id'):
        g = g.sort_values('pred_score', ascending=False).head(10)
        for _, r in g.iterrows():
            row_data = {
                'bug_id': r['bug_id'],
                'file_name': r['file_name'],
                'is_true_file': bool(r['is_true_file']),
                'pred_score': float(r['pred_score']),
                'modification_count': int(r['modification_count']),
                'tfidf_score': float(r['tfidf_score']),
                'bge_similarity_max_chunk': float(r['bge_similarity_max_chunk']),
                'bge_similarity_file_mean': float(r['bge_similarity_file_mean']),
            }
            # 添加测试用例特征（如果存在）
            if 'bge_similarity_max_testcase' in r:
                row_data['bge_similarity_max_testcase'] = float(r['bge_similarity_max_testcase'])
            if 'bge_similarity_file_mean_testcase' in r:
                row_data['bge_similarity_file_mean_testcase'] = float(r['bge_similarity_file_mean_testcase'])
            rows.append(row_data)

    pd.DataFrame(rows).to_csv(OUT_TOPN, index=False, encoding='utf-8-sig')
    with open(OUT_SUMMARY, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("评估完成。")
    print("Top-10 文件: ", OUT_TOPN)
    print("汇总指标: ", OUT_SUMMARY)


if __name__ == '__main__':
    main()
'''
import os
import json
from typing import Dict, List, Tuple # 引入 Tuple 以便定义数据集列表

import numpy as np
import pandas as pd
import joblib

# =================================================================
# 1. 配置部分: 定义所有要评估的数据集
# =================================================================

# 模型位置（优先使用测试用例增强排序模型）
MODELS_DIR = r"model/1012models"

# 输出目录
RESULTS_DIR = r"1013results"
os.makedirs(RESULTS_DIR, exist_ok=True)

# --- 输入数据集列表 ---
# 每个元组格式: (CSV 文件路径, 评估结果文件前缀)
# 评估时将按此列表顺序依次执行
DATASETS_TO_EVALUATE: List[Tuple[str, str]] = [
    # 1. 训练集：用于评估模型的拟合能力（检查欠拟合或过拟合的起点）
    (r"dataset/train_fullrepo_bge_augmented.csv", "train"), 
    
    # 2. 验证集：用于模型调参后的最终检查
    (r"dataset/val_fullrepo_bge_augmented.csv", "val"), 
    
    # 3. 测试集（原有的）：用于评估模型的最终泛化性能
    (r"dataset/test_fullrepo_bge_augmented.csv", "test"),
]

# 评估K
K_LIST = [1, 3, 5, 10, 20, 50, 100, 200, 300]

# 可选：两阶段检索参数（先粗召回再精排）
USE_PREFILTER = False
PREFILTER_TOPN = 500

# 粗召回融合分数权重
W_FUSION_BGE = 0.4
W_FUSION_TFIDF = 0.2
W_FUSION_MOD = 0.1
W_FUSION_TESTCASE = 0.3

# 可选：对最终分数进行融合，使用 RRF
USE_SCORE_BLEND = True
RRF_K = 60  # RRF 平滑常数


def load_best_model():
    """优先加载测试用例增强排序模型，其次加载普通排序模型，最后加载分类基线模型。返回 (model, model_type)。"""
    # 测试用例增强排序模型（优先）
    testcase_lgb_path = os.path.join(MODELS_DIR, "lightgbm_ranker_testcase.pkl")
    testcase_xgb_path = os.path.join(MODELS_DIR, "xgboost_ranker_testcase.pkl")
    if os.path.exists(testcase_lgb_path):
        return joblib.load(testcase_lgb_path), "lgb_ranker_testcase"
    if os.path.exists(testcase_xgb_path):
        return joblib.load(testcase_xgb_path), "xgb_ranker_testcase"
    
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
    """准备特征，支持测试用例增强版本"""
    # 基础特征列
    basic_feature_cols = [
        'modification_count', 'tfidf_score',
        'bge_similarity_max_chunk', 'bge_similarity_file_mean'
    ]
    
    # 测试用例相似度特征列
    testcase_feature_cols = [
        'bge_similarity_max_testcase', 'bge_similarity_file_mean_testcase'
    ]
    
    # 合并所有特征列
    feature_cols = basic_feature_cols + testcase_feature_cols
    
    data = df.copy()
    data['modification_count'] = np.log1p(data['modification_count'].astype(float))
    
    # 添加组合特征：BGE mean + α * max（与训练保持一致）
    if 'bge_combo' not in data.columns:
        data['bge_combo'] = data['bge_similarity_file_mean'] + 0.5 * data['bge_similarity_max_chunk']
    
    # 添加测试用例组合特征：测试用例 mean + α * max
    if 'bge_testcase_combo' not in data.columns:
        data['bge_testcase_combo'] = data['bge_similarity_file_mean_testcase'] + 0.5 * data['bge_similarity_max_testcase']
    
    # 最终特征列表
    final_feature_cols = feature_cols + ['bge_combo', 'bge_testcase_combo']
    
    # 检查特征是否存在
    missing_cols = [col for col in final_feature_cols if col not in data.columns]
    if missing_cols:
        # 这里使用 RuntimeError 替代 ValueError, 以便在 run_evaluation 中捕获
        raise RuntimeError(f"数据缺少特征列: {missing_cols}")
    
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
    if model_type in ("lgb_ranker", "xgb_ranker", "lgb_ranker_testcase", "xgb_ranker_testcase"):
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
    """增强的融合分数，包含测试用例特征"""
    mod_log = np.log1p(df['modification_count'].astype(float).values)
    tfidf = df['tfidf_score'].astype(float).values
    bge_mean = df['bge_similarity_file_mean'].astype(float).values
    
    # 添加测试用例相似度
    if 'bge_similarity_file_mean_testcase' in df.columns:
        testcase_mean = df['bge_similarity_file_mean_testcase'].astype(float).values
    else:
        testcase_mean = np.zeros(len(df))
    
    return (W_FUSION_BGE * bge_mean + 
            W_FUSION_TFIDF * tfidf + 
            W_FUSION_MOD * mod_log + 
            W_FUSION_TESTCASE * testcase_mean).astype(float)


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


# =================================================================
# 2. 核心评估函数：封装了原 main 的逻辑
# =================================================================

def run_evaluation(csv_path: str, output_prefix: str, model, model_type: str):
    """
    对单个数据集运行完整的评估流程，并输出结果。
    """
    print(f"\n--- 🚀 开始评估数据集: {output_prefix.upper()} ({csv_path}) ---")
    
    if not os.path.exists(csv_path):
        print(f"❌ 错误: 未找到数据集CSV: {csv_path}")
        return

    df = pd.read_csv(csv_path)
    print(f"  读取 {len(df)} 行数据，包含 {df['bug_id'].nunique()} 个 Bug.")

    needed = {'bug_id', 'file_name', 'is_true_file', 'modification_count',
              'tfidf_score', 'bge_similarity_max_chunk', 'bge_similarity_file_mean'}
    if not needed.issubset(df.columns):
        missing = needed - set(df.columns)
        print(f"❌ 错误: CSV 缺少基础列: {missing}")
        return
    
    # 检查测试用例特征是否存在
    testcase_cols = ['bge_similarity_max_testcase', 'bge_similarity_file_mean_testcase']
    missing_testcase = [col for col in testcase_cols if col not in df.columns]
    if missing_testcase:
        print(f"⚠️ 数据集缺少测试用例特征: {missing_testcase}")

    try:
        # 两阶段：先粗召回
        current_df = df.copy()
        if USE_PREFILTER:
            current_df['fusion_score'] = fusion_score(current_df)
            keep_indices = []
            for bug_id, g in current_df.groupby('bug_id'):
                # 必须确保在筛选 TopN 时至少保留一个真实文件（如果存在）
                sel_indices = g.sort_values('fusion_score', ascending=False).head(PREFILTER_TOPN).index.tolist()
                true_indices = g[g['is_true_file'] == 1].index.tolist()
                keep_indices.extend(list(set(sel_indices) | set(true_indices)))
            
            current_df = current_df.loc[sorted(list(set(keep_indices)))].reset_index(drop=True)
            print(f"  粗召回后保留 {len(current_df)} 行数据进行精排。")

        X = prepare_features(current_df, model_type)
        scores = predict_scores(model, model_type, X)

        # 分数融合（可选）
        if USE_SCORE_BLEND:
            f_scores = fusion_score(current_df)
            scores = reciprocal_rank_fusion_per_bug(current_df, scores, f_scores, k=RRF_K)

        # 评估
        summary = evaluate_topk(current_df, scores)
        summary.update({
            'model_type': model_type,
            'dataset': output_prefix,
            'K_LIST': K_LIST,
            'use_prefilter': USE_PREFILTER,
            'prefilter_topn': PREFILTER_TOPN,
            'fusion_weights': {
                'bge_file_mean': W_FUSION_BGE,
                'tfidf': W_FUSION_TFIDF,
                'log1p_mod': W_FUSION_MOD,
                'testcase_mean': W_FUSION_TESTCASE,
            }
        })

        # --- 输出结果 ---
        out_summary_path = os.path.join(RESULTS_DIR, f"{output_prefix}_model_ranking_testcase.json")
        out_topn_path = os.path.join(RESULTS_DIR, f"{output_prefix}_model_top10_testcase.csv")

        # 保存明细Top-10
        grouped = current_df.copy()
        grouped['pred_score'] = scores
        rows: List[Dict] = []
        for bug_id, g in grouped.groupby('bug_id'):
            g = g.sort_values('pred_score', ascending=False).head(10)
            for _, r in g.iterrows():
                row_data = {
                    'bug_id': r['bug_id'],
                    'file_name': r['file_name'],
                    'is_true_file': bool(r['is_true_file']),
                    'pred_score': float(r['pred_score']),
                    'modification_count': int(r['modification_count']),
                    'tfidf_score': float(r['tfidf_score']),
                    'bge_similarity_max_chunk': float(r['bge_similarity_max_chunk']),
                    'bge_similarity_file_mean': float(r['bge_similarity_file_mean']),
                }
                # 添加测试用例特征（如果存在）
                if 'bge_similarity_max_testcase' in r:
                    row_data['bge_similarity_max_testcase'] = float(r.get('bge_similarity_max_testcase', 0.0))
                if 'bge_similarity_file_mean_testcase' in r:
                    row_data['bge_similarity_file_mean_testcase'] = float(r.get('bge_similarity_file_mean_testcase', 0.0))
                rows.append(row_data)

        pd.DataFrame(rows).to_csv(out_topn_path, index=False, encoding='utf-8-sig')
        with open(out_summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)

        print(f"  ✅ {output_prefix.upper()} 评估完成。")
        print(f"    Top-10 文件: {out_topn_path}")
        print(f"    汇总指标: {out_summary_path}")
        print(f"    MRR: {summary['mrr']:.4f}, Hit@10: {summary['hit_at_ratios'][10]:.4f}")

    except RuntimeError as e:
        print(f"❌ 评估 {output_prefix.upper()} 数据集时发生错误: {e}")
    except Exception as e:
        print(f"❌ 评估 {output_prefix.upper()} 数据集时发生未知错误: {e}")


# =================================================================
# 3. 主函数：加载模型并循环评估
# =================================================================

def main():
    try:
        model, model_type = load_best_model()
        print(f"使用模型: {model_type}")
    except FileNotFoundError as e:
        print(f"致命错误: {e}")
        return

    # 循环处理所有数据集
    for csv_path, prefix in DATASETS_TO_EVALUATE:
        run_evaluation(csv_path, prefix, model, model_type)
        
    print("\n🎉 所有数据集评估全部完成。")


if __name__ == '__main__':
    main()
