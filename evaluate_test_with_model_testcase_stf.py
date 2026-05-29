# 评估模型：测试用例增强 + STF 特征
import os
import json
from typing import Dict, List

import numpy as np
import pandas as pd
import joblib

# 输入数据：带测试用例 & STF 的增强版本
TEST_CSV = r"dataset/test_fullrepo_bge_augmented_stf.csv"

# 模型位置（优先使用 testcase+STF 排序模型）
MODELS_DIR = r"model/0106models"

# 输出
RESULTS_DIR = r"results"
os.makedirs(RESULTS_DIR, exist_ok=True)
OUT_SUMMARY = os.path.join(RESULTS_DIR, "test_model_ranking_testcase_stf.json")
OUT_TOPN = os.path.join(RESULTS_DIR, "test_model_top10_testcase_stf.csv")

# 评估 K
K_LIST = [1, 3, 5, 10, 20, 50, 100, 150, 200]

# 可选：两阶段检索（粗召回）
USE_PREFILTER = False
PREFILTER_TOPN = 500

# 粗召回融合分数 = w1*bge_file_mean + w2*tfidf + w3*log1p(mod) + w4*testcase_mean
W_FUSION_BGE = 0.4
W_FUSION_TFIDF = 0.2
W_FUSION_MOD = 0.1
W_FUSION_TESTCASE = 0.3

# 可选：最终分数融合（模型分数 + 粗排分数）用 RRF
USE_SCORE_BLEND = True
RRF_K = 60  # 常见取值 60


def load_best_model():
    """优先加载 testcase+STF 排序模型；否则回退到 testcase 排序模型，再到基础排序/分类模型。"""
    # testcase + STF
    lgb_tcs_stf = os.path.join(MODELS_DIR, "lightgbm_ranker_testcase_stf.pkl")
    xgb_tcs_stf = os.path.join(MODELS_DIR, "xgboost_ranker_testcase_stf.pkl")
    if os.path.exists(lgb_tcs_stf):
        return joblib.load(lgb_tcs_stf), "lgb_ranker_testcase_stf"
    if os.path.exists(xgb_tcs_stf):
        return joblib.load(xgb_tcs_stf), "xgb_ranker_testcase_stf"

    # testcase（无 STF）
    lgb_tcs = os.path.join(MODELS_DIR, "lightgbm_ranker_testcase.pkl")
    xgb_tcs = os.path.join(MODELS_DIR, "xgboost_ranker_testcase.pkl")
    if os.path.exists(lgb_tcs):
        return joblib.load(lgb_tcs), "lgb_ranker_testcase"
    if os.path.exists(xgb_tcs):
        return joblib.load(xgb_tcs), "xgb_ranker_testcase"

    # 基础排序模型
    lgb_path = os.path.join(MODELS_DIR, "lightgbm_ranker.pkl")
    xgb_path = os.path.join(MODELS_DIR, "xgboost_ranker.pkl")
    if os.path.exists(lgb_path):
        return joblib.load(lgb_path), "lgb_ranker"
    if os.path.exists(xgb_path):
        return joblib.load(xgb_path), "xgb_ranker"

    # 分类模型
    for name in ["logistic_regression.pkl", "xgboost.pkl", "random_forest.pkl", "svm.pkl"]:
        p = os.path.join(MODELS_DIR, name)
        if os.path.exists(p):
            return joblib.load(p), name.replace(".pkl", "")

    raise FileNotFoundError("未在 model/models 下找到可用模型。")


def prepare_features(df: pd.DataFrame, model_type: str):
    """准备特征，兼容 testcase+STF / testcase / 基础 模型。"""
    # 基础特征
    basic = [
        "modification_count",
        "tfidf_score",
        "bge_similarity_max_chunk",
        "bge_similarity_file_mean",
    ]
    # 测试用例特征
    testcase = [
        "bge_similarity_max_testcase",
        "bge_similarity_file_mean_testcase",
    ]
    # STF 特征（20）
    stf = [
        "stf_has_unary_op",
        "stf_has_binary_op",
        "stf_has_reduction_op",
        "stf_has_parentheses",
        "stf_has_nested_expr",
        "stf_has_bit_select",
        "stf_has_part_select",
        "stf_has_zero_width",
        "stf_has_signed",
        "stf_has_cast",
        "stf_has_assign",
        "stf_has_always",
        "stf_has_always_comb",
        "stf_has_initial",
        "stf_has_generate",
        "stf_has_param",
        "stf_has_function",
        "stf_has_task",
        "stf_expr_op_count",
        "stf_testcase_lines",
    ]

    data = df.copy()
    data["modification_count"] = np.log1p(data["modification_count"].astype(float))

    # 判定是否需要 STF / testcase 特征
    need_stf = model_type.endswith("_testcase_stf")
    need_testcase = need_stf or model_type.endswith("_testcase")

    feature_cols = basic.copy()
    if need_testcase:
        feature_cols += testcase
    if need_stf:
        feature_cols += stf

    # 组合特征
    data["bge_combo"] = data["bge_similarity_file_mean"] + 0.5 * data["bge_similarity_max_chunk"]
    if need_testcase:
        data["bge_testcase_combo"] = (
            data["bge_similarity_file_mean_testcase"] + 0.5 * data["bge_similarity_max_testcase"]
        )

    final_cols = feature_cols + (["bge_combo"] if "bge_combo" in data.columns else [])
    if need_testcase and "bge_testcase_combo" in data.columns:
        final_cols += ["bge_testcase_combo"]

    missing = [c for c in final_cols if c not in data.columns]
    if missing:
        raise ValueError(f"测试数据缺少特征列: {missing}")

    X = data[final_cols].values.astype(float)

    # SVM scaler
    if model_type == "svm":
        scaler_path = os.path.join(MODELS_DIR, "scaler.pkl")
        if os.path.exists(scaler_path):
            scaler = joblib.load(scaler_path)
            X = scaler.transform(X)
    return X


def predict_scores(model, model_type: str, X: np.ndarray) -> np.ndarray:
    if model_type in (
        "lgb_ranker",
        "xgb_ranker",
        "lgb_ranker_testcase",
        "xgb_ranker_testcase",
        "lgb_ranker_testcase_stf",
        "xgb_ranker_testcase_stf",
    ):
        return np.asarray(model.predict(X), dtype=float)

    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X)
        return np.asarray(proba[:, 1], dtype=float)

    if hasattr(model, "decision_function"):
        return np.asarray(model.decision_function(X), dtype=float)

    return np.asarray(model.predict(X), dtype=float)


def fusion_score(df: pd.DataFrame) -> np.ndarray:
    mod_log = np.log1p(df["modification_count"].astype(float).values)
    tfidf = df["tfidf_score"].astype(float).values
    bge_mean = df["bge_similarity_file_mean"].astype(float).values
    testcase_mean = (
        df["bge_similarity_file_mean_testcase"].astype(float).values
        if "bge_similarity_file_mean_testcase" in df.columns
        else np.zeros(len(df))
    )
    return (
        W_FUSION_BGE * bge_mean
        + W_FUSION_TFIDF * tfidf
        + W_FUSION_MOD * mod_log
        + W_FUSION_TESTCASE * testcase_mean
    ).astype(float)


def reciprocal_rank_fusion_per_bug(df: pd.DataFrame, model_scores: np.ndarray, fusion_scores: np.ndarray, k: int = RRF_K) -> np.ndarray:
    final = np.zeros(len(df), dtype=float)
    for _, g in df.groupby("bug_id"):
        idx = g.index.values
        order_model = np.argsort(-model_scores[idx])
        ranks_model = np.empty_like(order_model)
        ranks_model[order_model] = np.arange(1, len(idx) + 1)

        order_fusion = np.argsort(-fusion_scores[idx])
        ranks_fusion = np.empty_like(order_fusion)
        ranks_fusion[order_fusion] = np.arange(1, len(idx) + 1)

        rrf = 1.0 / (k + ranks_model) + 1.0 / (k + ranks_fusion)
        final[idx] = rrf.astype(float)
    return final


def evaluate_topk(df: pd.DataFrame, scores: np.ndarray) -> Dict:
    grouped = df.groupby("bug_id")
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

    for _, group in grouped:
        total_bugs += 1
        g = group.copy()
        g["pred_score"] = scores[g.index]
        g = g.sort_values("pred_score", ascending=False)

        rel = [1 if v else 0 for v in g["is_true_file"].tolist()]

        for k in K_LIST:
            if any(rel[:k]):
                hit_at[k] += 1

        mrr = 0.0
        for i, r in enumerate(rel):
            if r == 1:
                mrr = 1.0 / (i + 1)
                break
        mrr_list.append(mrr)

        ndcg_list.append(_ndcg_at_k(rel, k=10))

    summary = {
        "total_bugs": int(total_bugs),
        "hit_counts": {k: int(v) for k, v in hit_at.items()},
        "hit_at_ratios": {k: (hit_at[k] / total_bugs) if total_bugs else 0.0 for k in K_LIST},
        "mrr": float(np.mean(mrr_list)) if mrr_list else 0.0,
        "ndcg@10": float(np.mean(ndcg_list)) if ndcg_list else 0.0,
    }
    return summary


def main():
    if not os.path.exists(TEST_CSV):
        raise FileNotFoundError(f"未找到测试集CSV: {TEST_CSV}")

    df = pd.read_csv(TEST_CSV)

    # 基础必需列
    needed_basic = {
        "bug_id",
        "file_name",
        "is_true_file",
        "modification_count",
        "tfidf_score",
        "bge_similarity_max_chunk",
        "bge_similarity_file_mean",
    }
    if not needed_basic.issubset(df.columns):
        missing = needed_basic - set(df.columns)
        raise ValueError(f"测试CSV缺少基础列: {missing}")

    # 测试用例 & STF 列检查（有缺失会警告）
    testcase_cols = ["bge_similarity_max_testcase", "bge_similarity_file_mean_testcase"]
    stf_cols = [
        "stf_has_unary_op",
        "stf_has_binary_op",
        "stf_has_reduction_op",
        "stf_has_parentheses",
        "stf_has_nested_expr",
        "stf_has_bit_select",
        "stf_has_part_select",
        "stf_has_zero_width",
        "stf_has_signed",
        "stf_has_cast",
        "stf_has_assign",
        "stf_has_always",
        "stf_has_always_comb",
        "stf_has_initial",
        "stf_has_generate",
        "stf_has_param",
        "stf_has_function",
        "stf_has_task",
        "stf_expr_op_count",
        "stf_testcase_lines",
    ]
    missing_tc = [c for c in testcase_cols if c not in df.columns]
    missing_stf = [c for c in stf_cols if c not in df.columns]
    if missing_tc:
        print(f"⚠️ 测试数据缺少测试用例特征: {missing_tc}")
    if missing_stf:
        print(f"⚠️ 测试数据缺少 STF 特征: {missing_stf}")

    model, model_type = load_best_model()
    print(f"使用模型: {model_type}")

    # 粗召回
    if USE_PREFILTER:
        df = df.copy()
        df["fusion_score"] = fusion_score(df)
        keep = []
        for _, g in df.groupby("bug_id"):
            sel = g.sort_values("fusion_score", ascending=False).head(PREFILTER_TOPN).index.tolist()
            keep.extend(sel)
        df = df.loc[sorted(set(keep))].reset_index(drop=True)

    X = prepare_features(df, model_type)
    print(f"特征维度: {X.shape[1]}")
    scores = predict_scores(model, model_type, X)

    # 分数融合（RRF）
    if USE_SCORE_BLEND:
        f_scores = fusion_score(df)
        scores = reciprocal_rank_fusion_per_bug(df, scores, f_scores, k=RRF_K)

    summary = evaluate_topk(df, scores)
    summary.update(
        {
            "model_type": model_type,
            "models_dir": MODELS_DIR,
            "K_LIST": K_LIST,
            "use_prefilter": USE_PREFILTER,
            "prefilter_topn": PREFILTER_TOPN,
            "fusion_weights": {
                "bge_file_mean": W_FUSION_BGE,
                "tfidf": W_FUSION_TFIDF,
                "log1p_mod": W_FUSION_MOD,
                "testcase_mean": W_FUSION_TESTCASE,
            },
            "feature_dim": int(X.shape[1]),
        }
    )

    # Top-10 明细
    grouped = df.copy()
    grouped["pred_score"] = scores
    rows: List[Dict] = []
    for bug_id, g in grouped.groupby("bug_id"):
        g = g.sort_values("pred_score", ascending=False).head(10)
        for _, r in g.iterrows():
            row = {
                "bug_id": r["bug_id"],
                "file_name": r["file_name"],
                "is_true_file": bool(r["is_true_file"]),
                "pred_score": float(r["pred_score"]),
                "modification_count": int(r["modification_count"]),
                "tfidf_score": float(r["tfidf_score"]),
                "bge_similarity_max_chunk": float(r["bge_similarity_max_chunk"]),
                "bge_similarity_file_mean": float(r["bge_similarity_file_mean"]),
            }
            # 如果存在测试用例/ STF 特征就一并输出主要字段
            if "bge_similarity_max_testcase" in r:
                row["bge_similarity_max_testcase"] = float(r["bge_similarity_max_testcase"])
            if "bge_similarity_file_mean_testcase" in r:
                row["bge_similarity_file_mean_testcase"] = float(r["bge_similarity_file_mean_testcase"])
            if "stf_expr_op_count" in r:
                row["stf_expr_op_count"] = float(r["stf_expr_op_count"])
            if "stf_testcase_lines" in r:
                row["stf_testcase_lines"] = float(r["stf_testcase_lines"])
            rows.append(row)

    pd.DataFrame(rows).to_csv(OUT_TOPN, index=False, encoding="utf-8-sig")
    with open(OUT_SUMMARY, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("评估完成。")
    print("Top-10 文件: ", OUT_TOPN)
    print("汇总指标: ", OUT_SUMMARY)
    print(f"特征维度: {X.shape[1]}")


if __name__ == "__main__":
    main()