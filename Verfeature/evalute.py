import os
import json
import numpy as np
import pandas as pd
import joblib

# ===============================
# 路径
# ===============================
'''
TEST_CSV = "test_fullrepo_structured.csv"

MODELS_DIR = "Iverilog_models"
RESULTS_DIR = "Iverilog_results"
'''

TEST_CSV = "../data_Verilator/Verilator_test_fullrepo_structured.csv"

MODELS_DIR = "Verilator_models"
RESULTS_DIR = "Verilator_results"

os.makedirs(RESULTS_DIR, exist_ok=True)

OUT_SUMMARY = os.path.join(RESULTS_DIR, "ltest_ranking_metrics.json")
OUT_TOP10 = os.path.join(RESULTS_DIR, "ltest_top10_results.csv")

# ===============================
# 评估K
# ===============================

K_LIST = [1,3,5,10,20,50,100,150,200]

# ===============================
# 22特征
# ===============================

FEATURE_COLS = [

'modification_count',
'tfidf_score',
'bge_similarity_max_chunk',
'bge_similarity_file_mean',

'type_error',
'expression_error',
'scope_error',
'port_error',
'conditional_error',
'width_signed_error',

'expr_density',
'netlist_density',
'width_density',
'elab_density',
'backend_density',
'parser_density',

'match_expression',
'match_width',
'match_scope',
'match_type',
'match_port',
'match_cond'
]

# ===============================
# 加载模型
# ===============================

def load_model():

    for name in [
#        "xgb_ranker.pkl",
        "lgb_ranker.pkl"
    ]:

        path = os.path.join(MODELS_DIR,name)

        if os.path.exists(path):

            print("加载模型:",name)

            model = joblib.load(path)

            return model,name.replace(".pkl","")

    raise RuntimeError("未找到Ranker模型")


# ===============================
# 特征准备
# ===============================

def prepare_features(df):

    data = df.copy()

    data["modification_count"] = np.log1p(
        data["modification_count"].astype(float)
    )

    X = data[FEATURE_COLS].values.astype(float)

    return X


# ===============================
# 排序评估
# ===============================
def evaluate_ranking(df, scores):

    grouped = df.groupby("bug_id")

    hit_at = {k: 0 for k in K_LIST}
    count_at = {k: 0 for k in K_LIST}

    mrr_list = []
    ndcg_list = []

    total_bugs = 0

    for bug_id, group in grouped:

        total_bugs += 1

        g = group.copy()

        g["score"] = scores[g.index]

        g = g.sort_values("score", ascending=False)

        rel = [1 if x else 0 for x in g["is_true_file"]]

        # Hit@K
        for k in K_LIST:

            if any(rel[:k]):

                hit_at[k] += 1
                count_at[k] += 1

        # MRR
        rank = 0

        for i, r in enumerate(rel):

            if r == 1:
                rank = i + 1
                break

        if rank > 0:
            mrr_list.append(1 / rank)
        else:
            mrr_list.append(0)

        # NDCG@10
        rel_k = rel[:10]

        dcg = sum(
            r / np.log2(i + 2)
            for i, r in enumerate(rel_k)
        )

        ideal = sorted(rel_k, reverse=True)

        idcg = sum(
            r / np.log2(i + 2)
            for i, r in enumerate(ideal)
        )

        ndcg_list.append(dcg / idcg if idcg > 0 else 0)

    result = {

        "total_bugs": total_bugs,

        "TopK_count": {
            k: count_at[k]
            for k in K_LIST
        },

        "Hit@K_ratio": {
            k: hit_at[k] / total_bugs
            for k in K_LIST
        },

        "MRR": float(np.mean(mrr_list)),

        "NDCG@10": float(np.mean(ndcg_list))
    }

    return result


# ===============================
# 保存Top10
# ===============================

def save_top10(df,scores):

    rows = []

    df2 = df.copy()

    df2["score"] = scores

    for bug_id,g in df2.groupby("bug_id"):

        g = g.sort_values("score",ascending=False).head(10)

        for rank,(_,r) in enumerate(g.iterrows(),1):

            rows.append({

                "bug_id":r["bug_id"],
                "rank":rank,
                "file_name":r["file_name"],
                "is_true_file":r["is_true_file"],
                "score":r["score"]
            })

    pd.DataFrame(rows).to_csv(
        OUT_TOP10,
        index=False,
        encoding="utf-8-sig"
    )


# ===============================
# 主程序
# ===============================

def main():

    print("加载测试数据")

    df = pd.read_csv(TEST_CSV)

    needed = {"bug_id","file_name","is_true_file"}

    needed.update(FEATURE_COLS)

    missing = needed - set(df.columns)

    if missing:

        raise ValueError(
            f"缺少特征列: {missing}"
        )

    model,model_name = load_model()

    print("使用模型:",model_name)

    X = prepare_features(df)

    print("预测排序分数")

    scores = model.predict(X)

    print("评估缺陷定位")

    metrics = evaluate_ranking(df,scores)

    print(metrics)

    save_top10(df,scores)

    with open(OUT_SUMMARY,"w",encoding="utf-8") as f:

        json.dump(metrics,f,indent=2)

    print("\n评估完成")
    print("Top10:",OUT_TOP10)
    print("指标:",OUT_SUMMARY)


if __name__ == "__main__":
    main()
