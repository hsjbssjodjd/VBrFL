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

# 数据路径 - 使用包含STF特征的数据集
TRAIN_CSV = r"../data/train_hardneg_1_5_bge_stf.csv"
VAL_CSV = r"../data/val_hardneg_1_5_bge_stf.csv"

# 输出路径
RESULTS_DIR = r"results"
MODELS_DIR = r"models"
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)


def prepare_ranking_data(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, List[int], List[str]]:
    """准备排序数据：按 bug_id 排序，确保 group 与样本顺序对齐。
    
    Returns:
        X: 特征矩阵
        y: 标签向量
        groups: 组信息（每个bug的样本数）
        feature_names: 特征名称列表
    """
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
    
    # 合并所有特征
    feature_cols = basic_features + stf_features
    
    # 检查特征是否存在
    missing_features = [f for f in feature_cols if f not in df.columns]
    if missing_features:
        raise ValueError(f"缺少特征列: {missing_features}")
    
    # 先按 bug_id 排序，保证同一 query 的样本连续
    df_sorted = df.sort_values(['bug_id']).reset_index(drop=True)
    
    # 特征工程（与评估阶段保持一致）
    X = df_sorted[feature_cols].copy()
    
    # 对数变换修改次数
    X['modification_count'] = np.log1p(X['modification_count'])
    
    # 添加组合特征：BGE mean + α * max
    X['bge_combo'] = X['bge_similarity_file_mean'] + 0.5 * X['bge_similarity_max_chunk']
    
    # 最终特征列表（包含组合特征）
    final_feature_cols = feature_cols + ['bge_combo']
    
    # 标签（用于排序）
    y = df_sorted['is_true_file'].astype(int)
    
    # 组信息（每个 bug_id 的样本数，按出现顺序）
    groups = df_sorted.groupby('bug_id').size().tolist()
    
    return X.values, y.values, groups, final_feature_cols


def train_xgboost_ranker(X_train: np.ndarray, y_train: np.ndarray, groups_train: List[int],
                        X_val: np.ndarray, y_val: np.ndarray, groups_val: List[int]) -> XGBRanker:
    """训练XGBoost排序模型"""
    print("训练XGBoost排序模型...")
    
    # 创建排序模型（增强参数）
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


def train_lightgbm_ranker(X_train: np.ndarray, y_train: np.ndarray, groups_train: List[int],
                         X_val: np.ndarray, y_val: np.ndarray, groups_val: List[int]) -> lgb.LGBMRanker:
    """训练LightGBM排序模型"""
    print("训练LightGBM排序模型...")
    
    # 创建排序模型（增强参数）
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
        callbacks=[lgb.early_stopping(10), lgb.log_evaluation(0)]
    )
    
    return ranker


def evaluate_ranking_model(model, X_val: np.ndarray, val_df: pd.DataFrame, model_name: str) -> Dict:
    """评估排序模型"""
    print(f"\n评估 {model_name} 排序性能...")
    
    # 预测排序分数
    scores = model.predict(X_val)
    
    # 按bug_id分组评估
    grouped = val_df.groupby('bug_id')
    
    hit_at_k = {1: 0, 3: 0, 5: 0, 10: 0}
    mrr_scores = []
    ndcg_scores = []
    total_bugs = 0
    
    for bug_id, group in grouped:
        total_bugs += 1
        
        # 获取真实文件
        true_files = group[group['is_true_file'] == True]['file_name'].tolist()
        if not true_files:
            continue
        
        # 获取该组的预测分数
        group_indices = group.index
        group_scores = scores[group_indices]
        
        # 按分数排序
        group_with_scores = group.copy()
        group_with_scores['pred_score'] = group_scores
        sorted_group = group_with_scores.sort_values('pred_score', ascending=False)
        
        # 计算Hit@K
        for k in hit_at_k.keys():
            top_k_files = sorted_group.head(k)['file_name'].tolist()
            if any(true_file in top_k_files for true_file in true_files):
                hit_at_k[k] += 1
        
        # 计算MRR
        for i, (_, row) in enumerate(sorted_group.iterrows()):
            if row['file_name'] in true_files:
                mrr_scores.append(1.0 / (i + 1))
                break
        else:
            mrr_scores.append(0.0)
        
        # 计算NDCG
        relevance = [1 if row['file_name'] in true_files else 0 for _, row in sorted_group.iterrows()]
        ndcg = calculate_ndcg(relevance, k=10)
        ndcg_scores.append(ndcg)
    
    # 计算最终指标
    hit_at_k = {k: v / total_bugs for k, v in hit_at_k.items()}
    mrr = np.mean(mrr_scores)
    ndcg = np.mean(ndcg_scores)
    
    print(f"  Hit@1: {hit_at_k[1]:.4f}")
    print(f"  Hit@3: {hit_at_k[3]:.4f}")
    print(f"  Hit@5: {hit_at_k[5]:.4f}")
    print(f"  Hit@10: {hit_at_k[10]:.4f}")
    print(f"  MRR: {mrr:.4f}")
    print(f"  NDCG@10: {ndcg:.4f}")
    
    return {
        'hit_at_k': hit_at_k,
        'mrr': mrr,
        'ndcg': ndcg,
        'total_bugs': total_bugs
    }


def calculate_ndcg(relevance: List[int], k: int = 10) -> float:
    """计算NDCG@K"""
    if not relevance:
        return 0.0
    
    # 截断到前k个
    relevance = relevance[:k]
    
    # 计算DCG
    dcg = 0.0
    for i, rel in enumerate(relevance):
        dcg += rel / np.log2(i + 2)
    
    # 计算IDCG（理想情况下的DCG）
    idcg = 0.0
    for i in range(min(len(relevance), sum(relevance))):
        idcg += 1.0 / np.log2(i + 2)
    
    return dcg / idcg if idcg > 0 else 0.0


def main():
    """主函数"""
    print("开始训练排序模型（包含STF特征）...")
    print("=" * 60)
    
    # 加载数据
    print("加载数据...")
    train_df = pd.read_csv(TRAIN_CSV)
    val_df = pd.read_csv(VAL_CSV)
    
    print(f"训练集: {len(train_df)} 样本")
    print(f"验证集: {len(val_df)} 样本")
    
    # 准备排序数据
    X_train, y_train, groups_train, feature_names = prepare_ranking_data(train_df)
    X_val, y_val, groups_val, _ = prepare_ranking_data(val_df)
    
    print(f"训练组数: {len(groups_train)}")
    print(f"验证组数: {len(groups_val)}")
    print(f"特征维度: {X_train.shape[1]}")
    print(f"总特征数: {len(feature_names)}")
    print(f"  - 基础特征: 4")
    print(f"  - STF特征: 20")
    print(f"  - 组合特征: 1 (bge_combo)")
    
    # 训练模型
    models = {}
    results = {}
    
    try:
        # XGBoost排序模型
        xgb_model = train_xgboost_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val)
        models['xgboost_ranker'] = xgb_model
        results['xgboost_ranker'] = evaluate_ranking_model(xgb_model, X_val, val_df, "XGBoost排序模型")
        
        # 保存模型
        import joblib
        model_path = os.path.join(MODELS_DIR, 'xgboost_ranker_stf.pkl')
        joblib.dump(xgb_model, model_path)
        print(f"模型已保存: {model_path}")
        
    except Exception as e:
        print(f"XGBoost排序模型训练失败: {e}")
        import traceback
        traceback.print_exc()
    
    try:
        # LightGBM排序模型
        lgb_model = train_lightgbm_ranker(X_train, y_train, groups_train, X_val, y_val, groups_val)
        models['lightgbm_ranker'] = lgb_model
        results['lightgbm_ranker'] = evaluate_ranking_model(lgb_model, X_val, val_df, "LightGBM排序模型")
        
        # 保存模型
        import joblib
        model_path = os.path.join(MODELS_DIR, 'lightgbm_ranker_stf.pkl')
        joblib.dump(lgb_model, model_path)
        print(f"模型已保存: {model_path}")
        
    except Exception as e:
        print(f"LightGBM排序模型训练失败: {e}")
        import traceback
        traceback.print_exc()
    
    # 保存结果（包含特征信息）
    print("\n保存结果...")
    output_results = {
        'feature_names': feature_names,
        'total_features': len(feature_names),
        'basic_features': 4,
        'stf_features': 20,
        'combo_features': 1,
        'model_results': results
    }
    
    output_file = os.path.join(RESULTS_DIR, 'ranking_results_stf.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_results, f, indent=2, ensure_ascii=False)
    
    print("=" * 60)
    print("排序模型训练完成！")
    print(f"模型保存在: {MODELS_DIR}/")
    print(f"结果保存在: {output_file}")
    print("\n模型文件（带_stf后缀）:")
    print("  - xgboost_ranker_stf.pkl")
    print("  - lightgbm_ranker_stf.pkl")


if __name__ == "__main__":
    main()

