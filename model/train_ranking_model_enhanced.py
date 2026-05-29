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
import joblib # 确保 joblib 用于模型加载/保存

# --- 配置参数 ---
# 数据路径 - 使用增强版本
TRAIN_CSV = r"../data/train_hardneg_1_5_bge_enhanced.csv"
VAL_CSV = r"../data/val_hardneg_1_5_bge_enhanced.csv"

# 输出路径
RESULTS_DIR = r"new_results"
MODELS_DIR = r"new_models"
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# 🚀 特征黑名单：根据特征重要性分析结果，移除噪音特征
FEATURE_BLACKLIST = [
    'is_codegen', 'is_infra', 'is_opt', 'is_parser', 
    'is_mid_ir_opt', 'is_example_dir', 'is_frontend', 
    'is_runtime', 'is_waveform', 'is_vvp', 'is_test_dir'
]


def prepare_ranking_data(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, List[int], List[str]]:
    """准备排序数据：按 bug_id 排序，确保 group 与样本顺序对齐，并过滤掉黑名单特征。"""
    
    # 基础特征列
    basic_feature_cols = [
        'modification_count', 'tfidf_score',
        'bge_similarity_max_chunk', 'bge_similarity_file_mean'
    ]
    
    # 结构特征列（所有is_开头的列，除了is_true_file）
    # ❗️ 核心改动：过滤掉黑名单特征 ❗️
    all_structural_cols = [col for col in df.columns 
                           if col.startswith('is_') and col != 'is_true_file']
    structural_feature_cols = [col for col in all_structural_cols 
                               if col not in FEATURE_BLACKLIST]
    
    # 合并所有特征列 (不包括 bge_combo，它在特征工程阶段添加)
    initial_feature_cols = basic_feature_cols + structural_feature_cols
    
    print(f"🔧 初始特征集大小 (未含组合特征): {len(initial_feature_cols)} 个")
    print(f"  已移除 {len(FEATURE_BLACKLIST)} 个噪音特征。")

    # 先按 bug_id 排序，保证同一 query 的样本连续
    df_sorted = df.sort_values(['bug_id']).reset_index(drop=True)

    # 特征工程
    X = df_sorted[initial_feature_cols].copy()
    X['modification_count'] = np.log1p(X['modification_count'])
    
    # 添加组合特征：BGE mean + α * max
    if 'bge_combo' not in X.columns:
        X['bge_combo'] = X['bge_similarity_file_mean'] + 0.5 * X['bge_similarity_max_chunk']
    
    # 最终特征列表
    final_feature_cols = initial_feature_cols + ['bge_combo']
    X = X[final_feature_cols]

    # 标签（用于排序）
    y = df_sorted['is_true_file'].astype(int)

    # 组信息（每个 bug_id 的样本数，按出现顺序）
    groups = df_sorted.groupby('bug_id').size().tolist()

    print(f"  最终特征数: {len(final_feature_cols)} 个")
    print(f"  样本数: {len(X)} 个")
    print(f"  Bug数: {len(groups)} 个")

    # 返回 NumPy 数组和最终特征名
    return X.values.astype(np.float32), y.values.astype(np.int32), groups, final_feature_cols


def train_lightgbm_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val):
    """训练LightGBM排序模型"""
    print("\n🚀 训练LightGBM排序模型 (精简特征集)...")
    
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
    print("\n🚀 训练XGBoost排序模型 (精简特征集)...")
    
    ranker = XGBRanker(
        objective='rank:pairwise',
        random_state=42,
        eval_metric='ndcg@10',
        n_estimators=500,
        max_depth=8,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        use_label_encoder=False # 避免未来版本警告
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
            
            # 相关性分数（这里使用 1/0 标签作为相关性）
            relevance = sorted_y_true[:k]
            
            # 计算 DCG
            # log2(i+1) 是折扣因子，i从0开始
            dcg = np.sum(relevance / np.log2(np.arange(2, k + 2)))
            
            # 计算 IDCG (理想DCG)
            ideal_sorted = np.sort(group_y_true)[::-1]
            ideal_relevance = ideal_sorted[:k]
            ideal_dcg = np.sum(ideal_relevance / np.log2(np.arange(2, k + 2)))
            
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
    # ❗️注意：为了区分，我们将保存的文件名加上 "_pruned" 后缀 ❗️
    model_path = os.path.join(MODELS_DIR, f"{model_name.lower()}_ranker_enhanced_pruned.pkl")
    joblib.dump(ranker, model_path)
    print(f"  模型已保存: {model_path}")
    
    # 保存特征重要性
    if hasattr(ranker, 'feature_importances_'):
        importances = getattr(ranker, 'feature_importances_')
        # 防御式对齐
        if len(importances) != len(feature_names):
            # 这是一个警告，因为在 prepare_ranking_data 中已经确保了对齐
            print(f"⚠️ 特征重要性长度({len(importances)})与特征名长度({len(feature_names)})不一致，请检查！")
            
        feature_importance = pd.DataFrame({
            'feature': feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        # ❗️保存的文件名也加上 "_pruned" 后缀❗️
        importance_path = os.path.join(RESULTS_DIR, f"{model_name.lower()}_feature_importance_enhanced_pruned.csv")
        feature_importance.to_csv(importance_path, index=False)
        print(f"  特征重要性已保存: {importance_path}")
    
    # 保存结果
    results = {
        'model_name': model_name,
        'ndcg_score': float(ndcg_score),
        'feature_count': len(feature_names),
        'structural_features': len([f for f in feature_names if f.startswith('is_')]),
        'basic_features': len([f for f in feature_names if not f.startswith('is_')])
    }
    
    # ❗️保存的文件名也加上 "_pruned" 后缀❗️
    results_path = os.path.join(RESULTS_DIR, f"{model_name.lower()}_results_enhanced_pruned.json")
    with open(results_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"  结果已保存: {results_path}")


def main():
    """主函数"""
    print("🚀 开始训练增强排序模型 (已移除噪音特征)")
    print("=" * 60)
    
    # 检查数据文件是否存在
    if not os.path.exists(TRAIN_CSV):
        print(f"❌ 训练数据文件不存在: {TRAIN_CSV}")
        print("请先运行 build_enhanced_training_dataset.py 构建增强训练集")
        return
    
    if not os.path.exists(VAL_CSV):
        print(f"❌ 验证数据文件不存在: {VAL_CSV}")
        print("请先运行 build_enhanced_validation_dataset.py 构建增强验证集")
        return
    
    # 加载数据
    print("📂 加载数据...")
    train_df = pd.read_csv(TRAIN_CSV)
    val_df = pd.read_csv(VAL_CSV)
    
    print(f"  训练集: {len(train_df)} 个样本")
    print(f"  验证集: {len(val_df)} 个样本")
    
    # 准备数据 (过滤特征)
    print("\n🔧 准备训练数据...")
    X_train, y_train, groups_train, train_feature_names = prepare_ranking_data(train_df)
    
    print("\n🔧 准备验证数据...")
    X_val, y_val, groups_val, val_feature_names = prepare_ranking_data(val_df)
    
    # 获取实际用于训练的特征名称
    feature_names = train_feature_names
    
    # 训练LightGBM模型
    lgb_ranker = train_lightgbm_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val)
    lgb_ndcg = evaluate_ranker(lgb_ranker, X_val, y_val, groups_val, "LightGBM")
    save_model_and_results(lgb_ranker, "LightGBM", feature_names, lgb_ndcg)
    
    # 训练XGBoost模型
    xgb_ranker = train_xgboost_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val)
    xgb_ndcg = evaluate_ranker(xgb_ranker, X_val, y_val, groups_val, "XGBoost")
    save_model_and_results(xgb_ranker, "XGBoost", feature_names, xgb_ndcg)
    
    print("\n🎉 增强排序模型训练完成!")
    print(f"📊 LightGBM NDCG@10: {lgb_ndcg:.4f} (精简特征集)")
    print(f"📊 XGBoost NDCG@10: {xgb_ndcg:.4f} (精简特征集)")


if __name__ == "__main__":
    main()
