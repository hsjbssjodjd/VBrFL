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

# 数据路径
TRAIN_CSV = r"../data/train_hardneg_1_5_bge.csv"
VAL_CSV = r"../data/val_hardneg_1_5_bge.csv"

# 输出路径
RESULTS_DIR = r"results"
MODELS_DIR = r"models"
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)


def load_data():
    """加载训练和验证数据"""
    print("📊 加载数据...")
    
    train_df = pd.read_csv(TRAIN_CSV)
    val_df = pd.read_csv(VAL_CSV)
    
    print(f"训练集: {len(train_df)} 样本")
    print(f"验证集: {len(val_df)} 样本")
    print(f"正样本比例: {train_df['is_true_file'].mean():.3f}")
    
    return train_df, val_df


def prepare_features(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    """准备特征和标签"""
    # 特征列
    feature_cols = [
        'modification_count', 'tfidf_score', 
        'bge_similarity_max_chunk', 'bge_similarity_file_mean'
    ]
    
    # 特征工程
    X = df[feature_cols].copy()
    
    # 对数变换修改次数
    X['modification_count'] = np.log1p(X['modification_count'])
    
    # 标签
    y = df['is_true_file'].astype(int)
    
    return X.values, y.values


def train_classification_models(X_train: np.ndarray, y_train: np.ndarray, 
                              X_val: np.ndarray, y_val: np.ndarray) -> Dict:
    """训练分类模型"""
    print("\n🤖 训练分类模型...")
    
    # 特征标准化
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    
    # 保存标准化器
    import joblib
    joblib.dump(scaler, os.path.join(MODELS_DIR, 'scaler.pkl'))
    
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
        
        # 保存模型
        if name == 'svm':
            joblib.dump(model, os.path.join(MODELS_DIR, f'{name}.pkl'))
        else:
            joblib.dump(model, os.path.join(MODELS_DIR, f'{name}.pkl'))
    
    return results


def evaluate_ranking_performance(df: pd.DataFrame, predictions: np.ndarray, 
                               model_name: str) -> Dict:
    """评估排序性能"""
    print(f"\n📈 评估 {model_name} 排序性能...")
    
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
    print("\n🔍 分析特征重要性...")
    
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
        
        for i, (feature, importance) in enumerate(zip(feature_names, importances)):
            importance_data.append({
                'model': name,
                'feature': feature,
                'importance': importance
            })
    
    # 创建重要性DataFrame
    importance_df = pd.DataFrame(importance_data)
    
    # 绘制特征重要性图
    plt.figure(figsize=(12, 8))
    sns.barplot(data=importance_df, x='importance', y='feature', hue='model')
    plt.title('特征重要性分析')
    plt.xlabel('重要性')
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, 'feature_importance.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 保存重要性数据
    importance_df.to_csv(os.path.join(RESULTS_DIR, 'feature_importance.csv'), index=False)
    
    print("特征重要性已保存到 results/feature_importance.png")


def save_results(classification_results: Dict, ranking_results: Dict):
    """保存结果"""
    print("\n💾 保存结果...")
    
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
        'feature_names': ['modification_count', 'tfidf_score', 
                         'bge_similarity_max_chunk', 'bge_similarity_file_mean']
    }
    
    with open(os.path.join(RESULTS_DIR, 'model_results.json'), 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"结果已保存到 {RESULTS_DIR}/model_results.json")


def main():
    """主函数"""
    print("🚀 开始训练缺陷定位模型...")
    
    # 加载数据
    train_df, val_df = load_data()
    
    # 准备特征
    X_train, y_train = prepare_features(train_df)
    X_val, y_val = prepare_features(val_df)
    
    feature_names = ['modification_count', 'tfidf_score', 
                    'bge_similarity_max_chunk', 'bge_similarity_file_mean']
    
    print(f"特征维度: {X_train.shape[1]}")
    print(f"特征名称: {feature_names}")
    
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
    save_results(classification_results, ranking_results)
    
    print("\n✅ 训练完成！")
    print(f"模型保存在: {MODELS_DIR}/")
    print(f"结果保存在: {RESULTS_DIR}/")


if __name__ == "__main__":
    main()
