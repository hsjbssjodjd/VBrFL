import os
import json
import numpy as np
import pandas as pd
from typing import List

from sklearn.inspection import permutation_importance
# 导入 ROC AUC 和 make_scorer
from sklearn.metrics import roc_auc_score, make_scorer 
import joblib


VAL_CSV = r"../data/val_hardneg_1_5_bge_enhanced.csv"
MODELS_DIR = r"new_models"
RESULTS_DIR = r"../new_results"
os.makedirs(RESULTS_DIR, exist_ok=True)


# --- FIX: Custom Scorer for LGBMRanker ---
# 🚀 最终修复：移除自定义函数，直接使用 make_scorer 强制调用 .predict()
custom_roc_auc_scorer = make_scorer(
    roc_auc_score, 
    greater_is_better=True,
    response_method='predict' # 明确告诉 scorer 调用 estimator.predict(X) 来获取分数
)
# ------------------------------------------


def load_best_model():
    """加载增强排序模型，优先 LightGBM"""
    lgb_path = os.path.join(MODELS_DIR, "lightgbm_ranker_enhanced.pkl")
    xgb_path = os.path.join(MODELS_DIR, "xgboost_ranker_enhanced.pkl")
    if os.path.exists(lgb_path):
        return joblib.load(lgb_path), "LightGBM"
    if os.path.exists(xgb_path):
        return joblib.load(xgb_path), "XGBoost"
    raise FileNotFoundError("No enhanced ranker model found in models/")


def prepare_features(df: pd.DataFrame) -> (np.ndarray, np.ndarray, List[str]):
    """准备特征矩阵 X，标签 y，和特征名称列表"""
    basic_cols = [
        'modification_count', 'tfidf_score',
        'bge_similarity_max_chunk', 'bge_similarity_file_mean'
    ]
    # 提取所有结构特征
    struct_cols = [c for c in df.columns if c.startswith('is_') and c != 'is_true_file']
    
    # 构建初始特征列表
    feature_cols = basic_cols + struct_cols

    data = df.copy()
    
    # 特征工程：对修改次数取对数
    data['modification_count'] = np.log1p(data['modification_count'].astype(float))
    
    # 特征工程：组合 BGE 相似度
    if 'bge_combo' not in data.columns:
        data['bge_combo'] = data['bge_similarity_file_mean'] + 0.5 * data['bge_similarity_max_chunk']
        
    feature_cols = feature_cols + ['bge_combo']

    # 提取特征矩阵和标签
    X = data[feature_cols].values.astype(float)
    y = data['is_true_file'].astype(int).values
    return X, y, feature_cols


def main():
    print("Loading model and validation data...")
    model, model_name = load_best_model()
    val_df = pd.read_csv(VAL_CSV)

    X, y, feature_names = prepare_features(val_df)

    print(f"Model: {model_name}")
    print(f"Features: {len(feature_names)}")
    
    # Permutation importance on validation set (approximate for ranking)
    print("Computing permutation importance (validation)...")
    # 使用自定义评分器进行计算
    pi = permutation_importance(model, X, y, scoring=custom_roc_auc_scorer, n_repeats=5, random_state=42, n_jobs=-1)

    imp_df = pd.DataFrame({
        'feature': feature_names,
        'permutation_importance_mean': pi.importances_mean,
        'permutation_importance_std': pi.importances_std
    }).sort_values('permutation_importance_mean', ascending=True)

    out_csv = os.path.join(RESULTS_DIR, 'permutation_importance_enhanced.csv')
    imp_df.to_csv(out_csv, index=False)
    print(f"Saved permutation importance to {out_csv}")

    # Print bottom 20 features for quick pruning
    print("\nLeast useful features (bottom 20, based on Permutation Importance):")
    # 打印置换重要性为负值或接近0的特征
    print(imp_df[imp_df['permutation_importance_mean'] <= 0.0001].head(20).to_string(index=False))

    # Also intersect with model builtin feature importances if available
    if hasattr(model, 'feature_importances_') and len(getattr(model, 'feature_importances_')) == len(feature_names):
        # 注意: LightGBM内置的重要性是基于分裂增益或计数，与置换重要性意义不同，但可作参考。
        fi_df = pd.DataFrame({
            'feature': feature_names,
            'model_importance': getattr(model, 'feature_importances_')
        }).sort_values('model_importance', ascending=True)
        out_fi = os.path.join(RESULTS_DIR, 'model_feature_importance_enhanced_aligned.csv')
        fi_df.to_csv(out_fi, index=False)
        print(f"Saved aligned model importances to {out_fi}")
        # quick view
        print("\nModel-importances bottom 20 (based on Model Gain/Count):")
        # 打印内置重要性为0的特征
        print(fi_df[fi_df['model_importance'] == 0].head(20).to_string(index=False))


if __name__ == '__main__':
    main()
