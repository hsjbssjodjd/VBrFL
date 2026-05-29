'''
import os
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

import xgboost as xgb
from xgboost import XGBRanker
import lightgbm as lgb
import joblib

# ==========================
# 数据路径
# ==========================

TRAIN_CSV = r"train_structured.csv"
VAL_CSV = r"val_structured.csv"

RESULTS_DIR = "result"
MODELS_DIR = "model"

os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)


# ==========================
# 22维特征
# ==========================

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


# ==========================
# 准备排序数据
# ==========================

def prepare_ranking_data(df: pd.DataFrame):

    df = df.sort_values("bug_id").reset_index(drop=True)

    X = df[FEATURE_COLS].copy()

    X["modification_count"] = np.log1p(X["modification_count"])

    y = df["is_true_file"].astype(int)

    groups = df.groupby("bug_id").size().tolist()

    return X.values, y.values, groups, df


# ==========================
# XGBoost Ranker
# ==========================

def train_xgb_ranker(X_train, y_train, g_train,
                     X_val, y_val, g_val):

    print("训练 XGBoost Ranker")

    model = XGBRanker(

        objective="rank:pairwise",

        eval_metric="ndcg@10",

        n_estimators=600,

        learning_rate=0.05,

        max_depth=7,

        subsample=0.8,

        colsample_bytree=0.8,

        random_state=42
    )

    model.fit(
        X_train,
        y_train,
        group=g_train,

        eval_set=[(X_val, y_val)],
        eval_group=[g_val],

        verbose=False
    )

    return model


# ==========================
# LightGBM Ranker
# ==========================

def train_lgb_ranker(X_train, y_train, g_train,
                     X_val, y_val, g_val):

    print("训练 LightGBM Ranker")

    model = lgb.LGBMRanker(

        objective="lambdarank",

        metric="ndcg",

        n_estimators=600,

        learning_rate=0.05,

        num_leaves=63,

        max_depth=8,

        feature_fraction=0.8,

        random_state=42
    )

    model.fit(

        X_train,
        y_train,

        group=g_train,

        eval_set=[(X_val, y_val)],
        eval_group=[g_val],

        callbacks=[lgb.early_stopping(20),
                   lgb.log_evaluation(0)]
    )

    return model


# ==========================
# NDCG
# ==========================

def calc_ndcg(rel, k=10):

    rel = rel[:k]

    dcg = sum(r / np.log2(i+2) for i, r in enumerate(rel))

    ideal = sorted(rel, reverse=True)

    idcg = sum(r / np.log2(i+2) for i, r in enumerate(ideal))

    return dcg / idcg if idcg > 0 else 0


# ==========================
# 排序评估
# ==========================

def evaluate(model, X_val, val_df):

    print("评估排序")

    scores = model.predict(X_val)

    val_df = val_df.copy()

    val_df["score"] = scores

    grouped = val_df.groupby("bug_id")

    hit1 = 0
    hit3 = 0
    hit5 = 0
    hit10 = 0

    mrr = []
    ndcg = []

    total = 0

    for bug, g in grouped:

        total += 1

        g = g.sort_values("score", ascending=False)

        rel = g["is_true_file"].tolist()

        if any(rel[:1]): hit1 += 1
        if any(rel[:3]): hit3 += 1
        if any(rel[:5]): hit5 += 1
        if any(rel[:10]): hit10 += 1

        rank = 0

        for i, r in enumerate(rel):

            if r:
                rank = i+1
                break

        mrr.append(1/rank if rank>0 else 0)

        ndcg.append(calc_ndcg(rel,10))

    result = {

        "Hit@1": hit1/total,
        "Hit@3": hit3/total,
        "Hit@5": hit5/total,
        "Hit@10": hit10/total,

        "MRR": float(np.mean(mrr)),
        "NDCG@10": float(np.mean(ndcg))
    }

    print(result)

    return result


# ==========================
# 主程序
# ==========================

def main():

    print("加载数据")

    train_df = pd.read_csv(TRAIN_CSV)
    val_df = pd.read_csv(VAL_CSV)

    print("train:", len(train_df))
    print("val:", len(val_df))

    X_train, y_train, g_train, train_df = prepare_ranking_data(train_df)
    X_val, y_val, g_val, val_df = prepare_ranking_data(val_df)

    print("train bugs:", len(g_train))
    print("val bugs:", len(g_val))

    # =================
    # XGBoost
    # =================

    xgb_model = train_xgb_ranker(
        X_train,y_train,g_train,
        X_val,y_val,g_val
    )

    joblib.dump(
        xgb_model,
        os.path.join(MODELS_DIR,"xgb_ranker.pkl")
    )

    res_xgb = evaluate(xgb_model,X_val,val_df)

    # =================
    # LightGBM
    # =================

    lgb_model = train_lgb_ranker(
        X_train,y_train,g_train,
        X_val,y_val,g_val
    )

    joblib.dump(
        lgb_model,
        os.path.join(MODELS_DIR,"lgb_ranker.pkl")
    )

    res_lgb = evaluate(lgb_model,X_val,val_df)

    results = {

        "xgboost":res_xgb,
        "lightgbm":res_lgb
    }

    with open(

        os.path.join(RESULTS_DIR,"ranking_results.json"),

        "w"

    ) as f:

        json.dump(results,f,indent=2)

    print("训练完成")


if __name__ == "__main__":

    main()
'''
import os
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

import xgboost as xgb
from xgboost import XGBRanker
import lightgbm as lgb
import joblib
import optuna
import shap
import matplotlib.pyplot as plt

# ==========================
# 数据路径
# ==========================

TRAIN_CSV = r"train_fullrepo_structured.csv"
VAL_CSV = r"val_fullrepo_structured.csv"


RESULTS_DIR = "Iverilog_results"
MODELS_DIR = "Iverilog_models"
'''
TRAIN_CSV = r"../data_Verilator/Verilator_train_fullrepo_structured.csv"
VAL_CSV = r"../data_Verilator/Verilator_val_fullrepo_structured.csv"


RESULTS_DIR = "Verilator_results"
MODELS_DIR = "Verilator_models"
'''
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# ==========================
# 22维特征
# ==========================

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

# ==========================
# 准备排序数据
# ==========================

def prepare_ranking_data(df: pd.DataFrame):

    df = df.sort_values("bug_id").reset_index(drop=True)

    X = df[FEATURE_COLS].copy()

    X["modification_count"] = np.log1p(X["modification_count"])

    y = df["is_true_file"].astype(int)

    groups = df.groupby("bug_id").size().tolist()

    return X.values, y.values, groups, df

# ==========================
# 自动调参 XGBoost
# ==========================
def tune_xgb(X_train,y_train,g_train,X_val,y_val,g_val,val_df):

    print("Optuna tuning XGBoost")

    def objective(trial):

        params = {

            "objective":"rank:pairwise",
            "eval_metric":"ndcg@10",

            "n_estimators":trial.suggest_int("n_estimators",200,800),

            "learning_rate":trial.suggest_float("learning_rate",0.01,0.1),

            "max_depth":trial.suggest_int("max_depth",4,10),

            "subsample":trial.suggest_float("subsample",0.6,1.0),

            "colsample_bytree":trial.suggest_float("colsample_bytree",0.6,1.0),

            "random_state":42
        }

        model = XGBRanker(**params)

        model.fit(

            X_train,y_train,
            group=g_train,

            eval_set=[(X_val,y_val)],
            eval_group=[g_val],

            verbose=False
        )

        pred = model.predict(X_val)

        ndcg = evaluate_ndcg_for_optuna(val_df, pred)

        return ndcg

    study = optuna.create_study(direction="maximize")

    study.optimize(objective,n_trials=50)

    print("best params:",study.best_params)

    return study.best_params

# ==========================
# XGBoost Ranker
# ==========================

def train_xgb_ranker(X_train,y_train,g_train,X_val,y_val,g_val,val_df):

    best_params = tune_xgb(
        X_train,y_train,g_train,
        X_val,y_val,g_val,
        val_df
    )

    model = XGBRanker(

        objective="rank:pairwise",
        eval_metric="ndcg@10",

        **best_params
    )

    model.fit(

        X_train,y_train,
        group=g_train,

        eval_set=[(X_val,y_val)],
        eval_group=[g_val],

        verbose=False
    )

    return model
# ==========================
# 自动调参 LightGBM
# ==========================

def tune_lgb(X_train, y_train, g_train, X_val, y_val, g_val, val_df):

    print("Optuna tuning LightGBM")

    def objective(trial):

        params = {

            "objective": "lambdarank",
            "metric": "ndcg",

            "n_estimators": trial.suggest_int("n_estimators", 200, 800),

            "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.1),

            "num_leaves": trial.suggest_int("num_leaves", 31, 255),

            "max_depth": trial.suggest_int("max_depth", 4, 10),

            "feature_fraction": trial.suggest_float("feature_fraction", 0.6, 1.0),

            "bagging_fraction": trial.suggest_float("bagging_fraction", 0.6, 1.0),

            "min_child_samples": trial.suggest_int("min_child_samples", 10, 50),

            "random_state": 42
        }

        model = lgb.LGBMRanker(**params)

        model.fit(
            X_train,
            y_train,
            group=g_train,

            eval_set=[(X_val, y_val)],
            eval_group=[g_val],

            callbacks=[lgb.log_evaluation(0)]
        )

        pred = model.predict(X_val)

        ndcg = evaluate_ndcg_for_optuna(val_df, pred)

        return ndcg

    study = optuna.create_study(direction="maximize")

    study.optimize(objective, n_trials=50)

    print("best params:", study.best_params)

    return study.best_params
# ==========================
# LightGBM Ranker
# ==========================

def train_lgb_ranker(X_train, y_train, g_train, X_val, y_val, g_val, val_df):

    best_params = tune_lgb(
        X_train, y_train, g_train,
        X_val, y_val, g_val,
        val_df
    )

    model = lgb.LGBMRanker(

        objective="lambdarank",

        metric="ndcg",

        label_gain=[0,1],

        lambdarank_truncation_level=10,

        **best_params
    )

    model.fit(

        X_train,
        y_train,

        group=g_train,

        eval_set=[(X_val, y_val)],
        eval_group=[g_val],

        callbacks=[
            lgb.early_stopping(20),
            lgb.log_evaluation(0)
        ]
    )

    return model

# ==========================
# NDCG
# ==========================

def calc_ndcg(rel, k=10):

    rel = rel[:k]

    dcg = sum(r / np.log2(i+2) for i, r in enumerate(rel))

    ideal = sorted(rel, reverse=True)

    idcg = sum(r / np.log2(i+2) for i, r in enumerate(ideal))

    return dcg / idcg if idcg > 0 else 0

def evaluate_ndcg_for_optuna(df, scores, k=10):

    df = df.copy()
    df["score"] = scores

    grouped = df.groupby("bug_id")

    ndcgs = []

    for bug, g in grouped:

        g = g.sort_values("score", ascending=False)

        rel = g["is_true_file"].tolist()

        ndcgs.append(calc_ndcg(rel, k))

    return float(np.mean(ndcgs))
# ==========================
# 排序评估
# ==========================

def evaluate(model, X_val, val_df):

    scores = model.predict(X_val)

    val_df = val_df.copy()

    val_df["score"] = scores

    grouped = val_df.groupby("bug_id")

    hit1 = hit3 = hit5 = hit10 = 0
    mrr = []
    ndcg = []

    total = 0

    for bug, g in grouped:

        total += 1

        g = g.sort_values("score", ascending=False)

        rel = g["is_true_file"].tolist()

        if any(rel[:1]): hit1 += 1
        if any(rel[:3]): hit3 += 1
        if any(rel[:5]): hit5 += 1
        if any(rel[:10]): hit10 += 1

        rank = 0

        for i, r in enumerate(rel):

            if r:
                rank = i+1
                break

        mrr.append(1/rank if rank>0 else 0)

        ndcg.append(calc_ndcg(rel,10))

    result = {

        "Hit@1": hit1/total,
        "Hit@3": hit3/total,
        "Hit@5": hit5/total,
        "Hit@10": hit10/total,
        "MRR": float(np.mean(mrr)),
        "NDCG@10": float(np.mean(ndcg))
    }

    print(result)

    return result

# ==========================
# Feature Importance
# ==========================
def plot_feature_importance(model):

    booster = model.get_booster()

    importance = booster.get_score(importance_type="gain")

    imp_df = pd.DataFrame({

        "feature": list(importance.keys()),
        "importance": list(importance.values())

    })

    imp_df = imp_df.sort_values("importance",ascending=False)

    imp_df.to_csv(

        os.path.join(RESULTS_DIR,"feature_importance.csv"),

        index=False
    )

    plt.figure(figsize=(8,6))

    plt.barh(imp_df["feature"],imp_df["importance"])

    plt.gca().invert_yaxis()

    plt.title("Feature Importance")

    plt.tight_layout()

    plt.savefig(

        os.path.join(RESULTS_DIR,"feature_importance.png")
    )
# ==========================
# SHAP解释
# ==========================
def shap_analysis(model, X_sample):
    print("SHAP explainability (Fixing...)")
    try:
        # 1. 获取底层的 booster
        booster = model.get_booster()
        
        # 2. 使用专门的 TreeExplainer
        explainer = shap.TreeExplainer(booster)
        
        # 3. 计算 SHAP 值 (对于排序模型，这里返回的是对分数的贡献)
        shap_values = explainer.shap_values(X_sample)

        # 4. 绘图
        plt.figure(figsize=(10, 8))
        # 注意：如果 shap_values 是列表（多分类），取对应索引；
        # 对于二分类/排序，直接传入即可。
        shap.summary_plot(
            shap_values, 
            X_sample, 
            feature_names=FEATURE_COLS, 
            show=False
        )
        
        plt.tight_layout()
        plt.savefig(os.path.join(RESULTS_DIR, "shap_summary.png"))
        plt.close()
        print("SHAP 图表已成功保存。")
    except Exception as e:
        print(f"SHAP 分析过程中出现错误，已跳过以继续后续训练: {e}")
# ==========================
# 主程序
# ==========================

def main():

    print("加载数据")

    train_df = pd.read_csv(TRAIN_CSV)
    val_df = pd.read_csv(VAL_CSV)

    X_train, y_train, g_train, train_df = prepare_ranking_data(train_df)
    X_val, y_val, g_val, val_df = prepare_ranking_data(val_df)

    # =================
    # XGBoost
    # =================

    xgb_model = train_xgb_ranker(
        X_train,y_train,g_train,
        X_val,y_val,g_val,val_df
    )

    joblib.dump(
        xgb_model,
        os.path.join(MODELS_DIR,"xgb_ranker.pkl")
    )

    res_xgb = evaluate(xgb_model,X_val,val_df)

    plot_feature_importance(xgb_model)

    shap_analysis(xgb_model,X_val[:500])

    # =================
    # LightGBM
    # =================

    lgb_model = train_lgb_ranker(
        X_train,y_train,g_train,
        X_val,y_val,g_val,val_df
    )

    joblib.dump(
        lgb_model,
        os.path.join(MODELS_DIR,"lgb_ranker.pkl")
    )

    res_lgb = evaluate(lgb_model,X_val,val_df)

    results = {

        "xgboost":res_xgb,
        "lightgbm":res_lgb
    }

    with open(

        os.path.join(RESULTS_DIR,"ranking_results.json"),

        "w"

    ) as f:

        json.dump(results,f,indent=2)

    print("训练完成")

if __name__ == "__main__":

    main()