import os
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

from sklearn.preprocessing import StandardScaler
import xgboost as xgb
from xgboost import XGBRanker
import lightgbm as lgb

# 数据路径（优先使用带 STF 的增强数据集）
TRAIN_CSV = r"../dataset/train_hardneg_1_5_bge_augmented_stf.csv"
VAL_CSV = r"../dataset/val_hardneg_1_5_bge_augmented_stf.csv"

# 输出路径
RESULTS_DIR = r"0106results"
MODELS_DIR = r"0106models"
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)


def prepare_ranking_data(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, List[int], List[str]]:
    """准备排序数据：按 bug_id 排序，保证 group 与样本顺序对齐。"""

    # 基础特征
    basic_feature_cols = [
        'modification_count', 'tfidf_score',
        'bge_similarity_max_chunk', 'bge_similarity_file_mean'
    ]

    # 测试用例相似度特征
    testcase_feature_cols = [
        'bge_similarity_max_testcase', 'bge_similarity_file_mean_testcase'
    ]

    # STF 特征（20 个）
    stf_feature_cols = [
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

    feature_cols = basic_feature_cols + testcase_feature_cols + stf_feature_cols

    # 列检查
    missing = [c for c in feature_cols if c not in df.columns]
    if missing:
        raise ValueError(f"缺少特征列: {missing}")

    # 按 bug_id 排序
    df_sorted = df.sort_values(['bug_id']).reset_index(drop=True)

    # 特征工程
    X = df_sorted[feature_cols].copy()
    X['modification_count'] = np.log1p(X['modification_count'])

    # 组合特征：文件相似度 + 测试用例相似度
    X['bge_combo'] = X['bge_similarity_file_mean'] + 0.5 * X['bge_similarity_max_chunk']
    X['bge_testcase_combo'] = X['bge_similarity_file_mean_testcase'] + 0.5 * X['bge_similarity_max_testcase']

    final_feature_cols = feature_cols + ['bge_combo', 'bge_testcase_combo']
    X = X[final_feature_cols]

    # 标签
    y = df_sorted['is_true_file'].astype(int)

    # group 信息
    groups = df_sorted.groupby('bug_id').size().tolist()

    print(f"🔧 使用特征: {len(final_feature_cols)} 个 "
          f"(基础{len(basic_feature_cols)}, 测试用例{len(testcase_feature_cols)}, "
          f"STF{len(stf_feature_cols)}, 组合2)")

    return X.values, y.values, groups, final_feature_cols


def train_lightgbm_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val):
    """训练 LightGBM 排序模型"""
    print("\n🚀 训练 LightGBM 排序模型...")
    ranker = lgb.LGBMRanker(
        objective='lambdarank',
        random_state=42,
        n_estimators=500,
        max_depth=8,
        learning_rate=0.05,
        num_leaves=63,
        feature_fraction=0.8,
        min_data_in_leaf=50,
        verbose=-1
    )
    ranker.fit(
        X_train, y_train,
        group=groups_train,
        eval_set=[(X_val, y_val)],
        eval_group=[groups_val],
        eval_metric='ndcg',
        callbacks=[lgb.early_stopping(50), lgb.log_evaluation(0)]
    )
    return ranker


def train_xgboost_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val):
    """训练 XGBoost 排序模型"""
    print("\n🚀 训练 XGBoost 排序模型...")
    ranker = XGBRanker(
        objective='rank:pairwise',
        random_state=42,
        eval_metric='ndcg@10',
        n_estimators=500,
        max_depth=8,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8
    )
    ranker.fit(
        X_train, y_train,
        group=groups_train,
        eval_set=[(X_val, y_val)],
        eval_group=[groups_val],
        verbose=False
    )
    return ranker


def evaluate_ranker(ranker, X_val, y_val, groups_val, model_name):
    """评估排序模型 (NDCG@10)"""
    print(f"\n📊 评估 {model_name} 模型...")
    y_pred = ranker.predict(X_val)

    ndcg_scores = []
    start_idx = 0
    for group_size in groups_val:
        end_idx = start_idx + group_size
        group_y_true = y_val[start_idx:end_idx]
        group_y_pred = y_pred[start_idx:end_idx]

        if len(group_y_true) > 0:
            sorted_idx = np.argsort(group_y_pred)[::-1]
            sorted_true = group_y_true[sorted_idx]

            k = min(10, len(sorted_true))
            dcg = np.sum(sorted_true[:k] / np.log2(np.arange(2, k + 2)))

            ideal_sorted = np.sort(group_y_true)[::-1]
            ideal_dcg = np.sum(ideal_sorted[:k] / np.log2(np.arange(2, k + 2)))

            ndcg = dcg / ideal_dcg if ideal_dcg > 0 else 0
            ndcg_scores.append(ndcg)

        start_idx = end_idx

    avg_ndcg = np.mean(ndcg_scores)
    print(f"  NDCG@10: {avg_ndcg:.4f}")
    return avg_ndcg


def save_model_and_results(ranker, model_name, feature_names, ndcg_score):
    """保存模型和结果"""
    print(f"\n💾 保存 {model_name} 模型和结果...")
    model_path = os.path.join(MODELS_DIR, f"{model_name.lower()}_ranker_testcase_stf.pkl")
    import pickle
    with open(model_path, 'wb') as f:
        pickle.dump(ranker, f)
    print(f"  模型已保存: {model_path}")

    # 特征重要性
    if hasattr(ranker, 'feature_importances_'):
        importances = getattr(ranker, 'feature_importances_')
        if len(importances) != len(feature_names):
            min_len = min(len(importances), len(feature_names))
            print(f"⚠️ 特征重要性长度({len(importances)})与特征名长度({len(feature_names)})不一致，已裁剪为 {min_len}")
            importances = importances[:min_len]
            feature_names = feature_names[:min_len]
        fi = pd.DataFrame({'feature': feature_names, 'importance': importances}) \
               .sort_values('importance', ascending=False)
        fi_path = os.path.join(RESULTS_DIR, f"{model_name.lower()}_feature_importance_testcase_stf.csv")
        fi.to_csv(fi_path, index=False)
        print(f"  特征重要性已保存: {fi_path}")

    results = {
        'model_name': model_name,
        'ndcg_score': float(ndcg_score),
        'feature_count': len(feature_names),
        'testcase_features': len([f for f in feature_names if 'testcase' in f]),
        'stf_features': len([f for f in feature_names if f.startswith('stf_')]),
        'basic_features': len([f for f in feature_names
                               if not f.startswith('stf_') and 'testcase' not in f and 'combo' not in f]),
        'combo_features': len([f for f in feature_names if 'combo' in f])
    }

    results_path = os.path.join(RESULTS_DIR, f"{model_name.lower()}_results_testcase_stf.json")
    with open(results_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"  结果已保存: {results_path}")


def main():
    print("🚀 开始训练 测试用例+STF 增强排序模型")
    print("=" * 60)

    # 文件检查
    for path in [TRAIN_CSV, VAL_CSV]:
        if not os.path.exists(path):
            print(f"❌ 数据文件不存在: {path}")
            return

    # 读取数据
    print("📂 加载数据...")
    train_df = pd.read_csv(TRAIN_CSV)
    val_df = pd.read_csv(VAL_CSV)
    print(f"  训练集: {len(train_df)} 样本")
    print(f"  验证集: {len(val_df)} 样本")

    # 准备数据
    print("\n🔧 准备训练数据...")
    X_train, y_train, groups_train, train_feature_names = prepare_ranking_data(train_df)

    print("\n🔧 准备验证数据...")
    X_val, y_val, groups_val, val_feature_names = prepare_ranking_data(val_df)

    # 保证特征对齐（以训练集为准）
    feature_names = train_feature_names

    # LightGBM
    lgb_ranker = train_lightgbm_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val)
    lgb_ndcg = evaluate_ranker(lgb_ranker, X_val, y_val, groups_val, "LightGBM")
    save_model_and_results(lgb_ranker, "LightGBM", feature_names, lgb_ndcg)

    # XGBoost
    xgb_ranker = train_xgboost_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val)
    xgb_ndcg = evaluate_ranker(xgb_ranker, X_val, y_val, groups_val, "XGBoost")
    save_model_and_results(xgb_ranker, "XGBoost", feature_names, xgb_ndcg)

    print("\n🎉 测试用例 + STF 增强排序模型训练完成!")
    print(f"📊 LightGBM NDCG@10: {lgb_ndcg:.4f}")
    print(f"📊 XGBoost NDCG@10: {xgb_ndcg:.4f}")
    print(f"🔧 总特征数: {len(feature_names)} 个")
    print(f"🧪 测试用例特征: {len([f for f in feature_names if 'testcase' in f])} 个")
    print(f"🏗️ STF 特征: {len([f for f in feature_names if f.startswith('stf_')])} 个")


if __name__ == "__main__":
    main()