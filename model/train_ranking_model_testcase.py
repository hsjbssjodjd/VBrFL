import os
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple


from sklearn.preprocessing import StandardScaler
import xgboost as xgb
from xgboost import XGBRanker
import lightgbm as lgb

# 数据路径 - 使用增强版本（包含测试用例特征）
TRAIN_CSV = r"../dataset/train_hardneg_1_5_bge_augmented.csv"
VAL_CSV = r"../dataset/val_hardneg_1_5_bge_augmented.csv"

# 输出路径
RESULTS_DIR = r"1012results"
MODELS_DIR = r"1012models"
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)


def prepare_ranking_data(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, List[int], List[str]]:
    """准备排序数据：按 bug_id 排序，确保 group 与样本顺序对齐。"""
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
    
    print(f"🔧 使用特征: {len(feature_cols)} 个")
    print(f"  基础特征: {len(basic_feature_cols)} 个")
    print(f"  测试用例特征: {len(testcase_feature_cols)} 个")

    # 先按 bug_id 排序，保证同一 query 的样本连续
    df_sorted = df.sort_values(['bug_id']).reset_index(drop=True)

    # 特征工程（与评估阶段保持一致）
    X = df_sorted[feature_cols].copy()
    X['modification_count'] = np.log1p(X['modification_count'])
    
    # 添加组合特征：BGE mean + α * max（如果还没有的话）
    if 'bge_combo' not in X.columns:
        X['bge_combo'] = X['bge_similarity_file_mean'] + 0.5 * X['bge_similarity_max_chunk']
    
    # 添加测试用例组合特征：测试用例 mean + α * max
    if 'bge_testcase_combo' not in X.columns:
        X['bge_testcase_combo'] = X['bge_similarity_file_mean_testcase'] + 0.5 * X['bge_similarity_max_testcase']
    
    # 最终特征列表（与模型训练严格对齐）
    final_feature_cols = [col for col in X.columns if col in feature_cols] + ['bge_combo', 'bge_testcase_combo']
    X = X[final_feature_cols]

    # 标签（用于排序）
    y = df_sorted['is_true_file'].astype(int)

    # 组信息（每个 bug_id 的样本数，按出现顺序）
    groups = df_sorted.groupby('bug_id').size().tolist()

    print(f"  最终特征数: {len(final_feature_cols)} 个")
    print(f"  样本数: {len(X)} 个")
    print(f"  Bug数: {len(groups)} 个")

    # 返回用于训练的特征名，确保与模型 feature_importances_ 一一对应
    return X.values, y.values, groups, final_feature_cols


def train_lightgbm_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val):
    """训练LightGBM排序模型"""
    print("\n🚀 训练LightGBM排序模型...")
    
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
    
    # 训练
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
    """训练XGBoost排序模型"""
    print("\n🚀 训练XGBoost排序模型...")
    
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
    
    # 训练
    ranker.fit(
        X_train, y_train,
        group=groups_train,
        eval_set=[(X_val, y_val)],
        eval_group=[groups_val],
        verbose=False
    )
    
    return ranker


def evaluate_ranker(ranker, X_val, y_val, groups_val, model_name):
    """评估排序模型"""
    print(f"\n📊 评估{model_name}模型...")
    
    # 预测
    y_pred = ranker.predict(X_val)
    
    # 计算NDCG@10
    ndcg_scores = []
    start_idx = 0
    
    for group_size in groups_val:
        end_idx = start_idx + group_size
        group_y_true = y_val[start_idx:end_idx]
        group_y_pred = y_pred[start_idx:end_idx]
        
        # 计算NDCG@10
        if len(group_y_true) > 0:
            # 按预测分数排序
            sorted_indices = np.argsort(group_y_pred)[::-1]
            sorted_y_true = group_y_true[sorted_indices]
            
            # 计算NDCG@10
            k = min(10, len(sorted_y_true))
            dcg = np.sum(sorted_y_true[:k] / np.log2(np.arange(2, k + 2)))
            
            # 理想DCG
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
    print(f"\n💾 保存{model_name}模型和结果...")
    
    # 保存模型
    model_path = os.path.join(MODELS_DIR, f"{model_name.lower()}_ranker_testcase.pkl")
    import pickle
    with open(model_path, 'wb') as f:
        pickle.dump(ranker, f)
    print(f"  模型已保存: {model_path}")
    
    # 保存特征重要性
    if hasattr(ranker, 'feature_importances_'):
        importances = getattr(ranker, 'feature_importances_')
        # 防御式对齐，避免长度不一致
        if len(importances) != len(feature_names):
            min_len = min(len(importances), len(feature_names))
            print(f"⚠️ 特征重要性长度({len(importances)})与特征名长度({len(feature_names)})不一致，已裁剪为 {min_len}")
            importances = importances[:min_len]
            feature_names = feature_names[:min_len]
        feature_importance = pd.DataFrame({
            'feature': feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        importance_path = os.path.join(RESULTS_DIR, f"{model_name.lower()}_feature_importance_testcase.csv")
        feature_importance.to_csv(importance_path, index=False)
        print(f"  特征重要性已保存: {importance_path}")
    
    # 保存结果
    results = {
        'model_name': model_name,
        'ndcg_score': float(ndcg_score),
        'feature_count': len(feature_names),
        'testcase_features': len([f for f in feature_names if 'testcase' in f]),
        'basic_features': len([f for f in feature_names if not 'testcase' in f])
    }
    
    results_path = os.path.join(RESULTS_DIR, f"{model_name.lower()}_results_testcase.json")
    with open(results_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"  结果已保存: {results_path}")


def main():
    """主函数"""
    print("🚀 开始训练测试用例增强排序模型")
    print("=" * 60)
    
    # 检查数据文件是否存在
    if not os.path.exists(TRAIN_CSV):
        print(f"❌ 训练数据文件不存在: {TRAIN_CSV}")
        print("请确保 dataset/train_hardneg_1_5_bge_augmented.csv 存在")
        return
    
    if not os.path.exists(VAL_CSV):
        print(f"❌ 验证数据文件不存在: {VAL_CSV}")
        print("请确保 dataset/val_hardneg_1_5_bge_augmented.csv 存在")
        return
    
    # 加载数据
    print("📂 加载数据...")
    train_df = pd.read_csv(TRAIN_CSV)
    val_df = pd.read_csv(VAL_CSV)
    
    print(f"  训练集: {len(train_df)} 个样本")
    print(f"  验证集: {len(val_df)} 个样本")
    
    # 检查测试用例特征是否存在
    testcase_cols = ['bge_similarity_max_testcase', 'bge_similarity_file_mean_testcase']
    missing_cols = [col for col in testcase_cols if col not in train_df.columns]
    if missing_cols:
        print(f"❌ 缺少测试用例特征列: {missing_cols}")
        return
    
    print(f"✅ 测试用例特征列存在: {testcase_cols}")
    
    # 准备数据
    print("\n🔧 准备训练数据...")
    X_train, y_train, groups_train, train_feature_names = prepare_ranking_data(train_df)
    
    print("\n🔧 准备验证数据...")
    X_val, y_val, groups_val, val_feature_names = prepare_ranking_data(val_df)
    
    # 获取实际用于训练的特征名称，严格对齐模型输入
    # 以训练集特征为准（训练和验证应一致）
    feature_names = train_feature_names
    
    # 训练LightGBM模型
    lgb_ranker = train_lightgbm_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val)
    lgb_ndcg = evaluate_ranker(lgb_ranker, X_val, y_val, groups_val, "LightGBM")
    save_model_and_results(lgb_ranker, "LightGBM", feature_names, lgb_ndcg)
    
    # 训练XGBoost模型
    xgb_ranker = train_xgboost_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val)
    xgb_ndcg = evaluate_ranker(xgb_ranker, X_val, y_val, groups_val, "XGBoost")
    save_model_and_results(xgb_ranker, "XGBoost", feature_names, xgb_ndcg)
    
    print("\n🎉 测试用例增强排序模型训练完成!")
    print(f"📊 LightGBM NDCG@10: {lgb_ndcg:.4f}")
    print(f"📊 XGBoost NDCG@10: {xgb_ndcg:.4f}")
    print(f"🔧 总特征数: {len(feature_names)} 个")
    print(f"🧪 测试用例特征: {len([f for f in feature_names if 'testcase' in f])} 个")


if __name__ == "__main__":
    main()
