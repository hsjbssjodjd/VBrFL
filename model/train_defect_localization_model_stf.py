import os
import json
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score, 
    precision_recall_curve, average_precision_score
)
import xgboost as xgb
from xgboost import XGBClassifier

import matplotlib.pyplot as plt
import seaborn as sns

# 数据路径 - 使用包含STF特征的数据集
TRAIN_CSV = r"../data/train_hardneg_1_5_bge_stf.csv"
VAL_CSV = r"../data/val_hardneg_1_5_bge_stf.csv"

# 输出路径
RESULTS_DIR = r"results"
MODELS_DIR = r"models"
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)


def load_data():
    """加载训练和验证数据"""
    print("加载数据...")
    
    train_df = pd.read_csv(TRAIN_CSV)
    val_df = pd.read_csv(VAL_CSV)
    
    print(f"训练集: {len(train_df)} 样本")
    print(f"验证集: {len(val_df)} 样本")
    print(f"正样本比例: {train_df['is_true_file'].mean():.3f}")
    
    return train_df, val_df


def prepare_features(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, List[str]]:
    """准备特征和标签
    
    Returns:
        X: 特征矩阵
        y: 标签向量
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
    
    # 特征工程
    X = df[feature_cols].copy()
    
    # 对数变换修改次数（仅对基础特征中的modification_count）
    if 'modification_count' in X.columns:
        X['modification_count'] = np.log1p(X['modification_count'])
    
    # 标签
    y = df['is_true_file'].astype(int)
    
    return X.values, y.values, feature_cols


def train_classification_models(X_train: np.ndarray, y_train: np.ndarray, 
                              X_val: np.ndarray, y_val: np.ndarray) -> Dict:
    """训练分类模型"""
    print("\n训练分类模型...")
    
    # 特征标准化
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    
    # 保存标准化器
    import joblib
    joblib.dump(scaler, os.path.join(MODELS_DIR, 'scaler_stf.pkl'))
    
    models = {
        'logistic_regression': LogisticRegression(random_state=42, max_iter=1000),
        'random_forest': RandomForestClassifier(n_estimators=100, random_state=42),
        'xgboost': XGBClassifier(random_state=42, eval_metric='logloss'),
        'svm': SVC(probability=True, random_state=42)
    }
    
    results = {}
    
    for name, model in models.items():
        print(f"\n训练 {name}...")
        
        # 训练模型
        if name == 'svm':
            model.fit(X_train_scaled, y_train)
            y_pred_proba = model.predict_proba(X_val_scaled)[:, 1]
        else:
            model.fit(X_train, y_train)
            y_pred_proba = model.predict_proba(X_val)[:, 1]
        
        # 预测
        y_pred = (y_pred_proba > 0.5).astype(int)
        
        # 评估
        auc = roc_auc_score(y_val, y_pred_proba)
        ap = average_precision_score(y_val, y_pred_proba)
        
        results[name] = {
            'model': model,
            'auc': auc,
            'ap': ap,
            'predictions': y_pred_proba
        }
        
        print(f"  AUC: {auc:.4f}")
        print(f"  AP: {ap:.4f}")
        
        # 保存模型（添加_stf后缀以区分）
        model_path = os.path.join(MODELS_DIR, f'{name}_stf.pkl')
        joblib.dump(model, model_path)
        print(f"  模型已保存: {model_path}")
    
    return results


def evaluate_ranking_performance(df: pd.DataFrame, predictions: np.ndarray, 
                               model_name: str) -> Dict:
    """评估排序性能"""
    print(f"\n评估 {model_name} 排序性能...")
    
    # 按bug_id分组
    grouped = df.groupby('bug_id')
    
    hit_at_k = {1: 0, 3: 0, 5: 0, 10: 0}
    mrr_scores = []
    total_bugs = 0
    
    for bug_id, group in grouped:
        total_bugs += 1
        
        # 获取真实文件
        true_files = group[group['is_true_file'] == True]['file_name'].tolist()
        if not true_files:
            continue
        
        # 按预测概率排序
        group_with_pred = group.copy()
        group_with_pred['pred_score'] = predictions[group.index]
        sorted_group = group_with_pred.sort_values('pred_score', ascending=False)
        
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
    
    # 计算最终指标
    hit_at_k = {k: v / total_bugs for k, v in hit_at_k.items()}
    mrr = np.mean(mrr_scores)
    
    print(f"  Hit@1: {hit_at_k[1]:.4f}")
    print(f"  Hit@3: {hit_at_k[3]:.4f}")
    print(f"  Hit@5: {hit_at_k[5]:.4f}")
    print(f"  Hit@10: {hit_at_k[10]:.4f}")
    print(f"  MRR: {mrr:.4f}")
    
    return {
        'hit_at_k': hit_at_k,
        'mrr': mrr,
        'total_bugs': total_bugs
    }


def analyze_feature_importance(models: Dict, feature_names: List[str]):
    """分析特征重要性"""
    print("\n分析特征重要性...")
    
    importance_data = []
    
    for name, result in models.items():
        model = result['model']
        
        if hasattr(model, 'feature_importances_'):
            # 随机森林、XGBoost
            importances = model.feature_importances_
        elif hasattr(model, 'coef_'):
            # 逻辑回归
            importances = np.abs(model.coef_[0])
        else:
            continue
        
        # 确保特征数量匹配
        if len(importances) != len(feature_names):
            print(f"  警告: {name} 特征重要性数量 ({len(importances)}) 与特征名称数量 ({len(feature_names)}) 不匹配")
            min_len = min(len(importances), len(feature_names))
            importances = importances[:min_len]
            feature_names_aligned = feature_names[:min_len]
        else:
            feature_names_aligned = feature_names
        
        for i, (feature, importance) in enumerate(zip(feature_names_aligned, importances)):
            importance_data.append({
                'model': name,
                'feature': feature,
                'importance': importance
            })
    
    # 创建重要性DataFrame
    importance_df = pd.DataFrame(importance_data)
    
    # 绘制特征重要性图（调整图形大小以适应更多特征）
    plt.figure(figsize=(14, 10))
    sns.barplot(data=importance_df, x='importance', y='feature', hue='model')
    plt.title('特征重要性分析 (包含STF特征)')
    plt.xlabel('重要性')
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, 'feature_importance_stf.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 保存重要性数据
    importance_df.to_csv(os.path.join(RESULTS_DIR, 'feature_importance_stf.csv'), index=False)
    
    print("特征重要性已保存到 results/feature_importance_stf.png")
    
    # 打印前10个最重要的特征（按平均重要性）
    if len(importance_df) > 0:
        avg_importance = importance_df.groupby('feature')['importance'].mean().sort_values(ascending=False)
        print("\n前10个最重要的特征（平均重要性）:")
        for i, (feature, importance) in enumerate(avg_importance.head(10).items(), 1):
            print(f"  {i}. {feature}: {importance:.4f}")


def save_results(classification_results: Dict, ranking_results: Dict, feature_names: List[str]):
    """保存结果"""
    print("\n保存结果...")
    
    # 分类结果
    classification_summary = {}
    for name, result in classification_results.items():
        classification_summary[name] = {
            'auc': result['auc'],
            'ap': result['ap']
        }
    
    # 排序结果
    ranking_summary = {}
    for name, result in ranking_results.items():
        ranking_summary[name] = {
            'hit_at_k': result['hit_at_k'],
            'mrr': result['mrr'],
            'total_bugs': result['total_bugs']
        }
    
    # 保存到JSON
    results = {
        'classification': classification_summary,
        'ranking': ranking_summary,
        'feature_names': feature_names,
        'total_features': len(feature_names),
        'basic_features': 4,
        'stf_features': 20
    }
    
    output_file = os.path.join(RESULTS_DIR, 'model_results_stf.json')
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"结果已保存到 {output_file}")


def main():
    """主函数"""
    print("开始训练缺陷定位模型（包含STF特征）...")
    print("=" * 60)
    
    # 加载数据
    train_df, val_df = load_data()
    
    # 准备特征
    X_train, y_train, feature_names = prepare_features(train_df)
    X_val, y_val, _ = prepare_features(val_df)
    
    print(f"\n特征维度: {X_train.shape[1]}")
    print(f"总特征数: {len(feature_names)}")
    print(f"  - 基础特征: 4")
    print(f"  - STF特征: 20")
    print(f"\n特征列表:")
    for i, feat in enumerate(feature_names, 1):
        print(f"  {i:2d}. {feat}")
    
    # 训练分类模型
    classification_results = train_classification_models(X_train, y_train, X_val, y_val)
    
    # 评估排序性能
    ranking_results = {}
    for name, result in classification_results.items():
        predictions = result['predictions']
        ranking_results[name] = evaluate_ranking_performance(val_df, predictions, name)
    
    # 分析特征重要性
    analyze_feature_importance(classification_results, feature_names)
    
    # 保存结果
    save_results(classification_results, ranking_results, feature_names)
    
    print("\n" + "=" * 60)
    print("训练完成！")
    print(f"模型保存在: {MODELS_DIR}/")
    print(f"结果保存在: {RESULTS_DIR}/")
    print("\n模型文件（带_stf后缀）:")
    print("  - logistic_regression_stf.pkl")
    print("  - random_forest_stf.pkl")
    print("  - xgboost_stf.pkl")
    print("  - svm_stf.pkl")
    print("  - scaler_stf.pkl")


if __name__ == "__main__":
    main()

