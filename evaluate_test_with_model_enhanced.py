import os
import json
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import joblib


# 输入数据（使用增强后的测试集，包含结构特征与 bge 基础列）
TEST_CSV = r"data/test_fullrepo_candidates_bge_enhanced.csv"

# 模型位置（优先使用增强排序模型）
MODELS_DIR = r"model/new_models"

# 结构特征文件（改用改进后的特征）
STRUCTURAL_FEATURES_CSV = r"data/improved_structural_features.csv"

# 输出
RESULTS_DIR = r"new_results"
os.makedirs(RESULTS_DIR, exist_ok=True)
OUT_SUMMARY = os.path.join(RESULTS_DIR, "test_model_ranking_enhanced.json")
OUT_TOPN = os.path.join(RESULTS_DIR, "test_model_top10_enhanced.csv")

# 评估K
K_LIST = [1, 3, 5, 10, 20, 50, 100, 300, 500]

# 可选：两阶段检索参数（先粗召回再精排）
USE_PREFILTER = True
PREFILTER_TOPN = 500

# 粗召回融合分数 = w1*bge_file_mean + w2*tfidf + w3*log1p(mod)
W_FUSION_BGE = 0.6
W_FUSION_TFIDF = 0.3
W_FUSION_MOD = 0.1

# 可选：对最终分数进行融合（模型分数 + 粗排融合分数），使用 RRF（Reciprocal Rank Fusion）
# **重要更新: 禁用融合，以测试模型的纯性能**
USE_SCORE_BLEND = False 
RRF_K = 60  # RRF 平滑常数，常见取值 60


def load_best_model():
    """优先加载增强排序模型，其次加载普通排序模型，最后加载分类基线模型。返回 (model, model_type)。"""
    # 增强排序模型（优先）
    enhanced_lgb_path = os.path.join(MODELS_DIR, "lightgbm_ranker_enhanced.pkl")
    enhanced_xgb_path = os.path.join(MODELS_DIR, "xgboost_ranker_enhanced.pkl")
    if os.path.exists(enhanced_lgb_path):
        return joblib.load(enhanced_lgb_path), "lgb_ranker_enhanced"
    if os.path.exists(enhanced_xgb_path):
        return joblib.load(enhanced_xgb_path), "xgb_ranker_enhanced"
    
    # 普通排序模型
    lgb_path = os.path.join(MODELS_DIR, "lightgbm_ranker.pkl")
    xgb_rank_path = os.path.join(MODELS_DIR, "xgboost_ranker.pkl")
    if os.path.exists(lgb_path):
        return joblib.load(lgb_path), "lgb_ranker"
    if os.path.exists(xgb_rank_path):
        return joblib.load(xgb_rank_path), "xgb_ranker"

    # 分类模型（按优先级）
    for name in ["logistic_regression.pkl", "xgboost.pkl", "random_forest.pkl", "svm.pkl"]:
        path = os.path.join(MODELS_DIR, name)
        if os.path.exists(path):
            return joblib.load(path), name.replace(".pkl", "")

    raise FileNotFoundError("未找到任何可用的模型文件")


def load_structural_features():
    """加载结构特征"""
    if os.path.exists(STRUCTURAL_FEATURES_CSV):
        structural_df = pd.read_csv(STRUCTURAL_FEATURES_CSV)
        print(f"✅ 加载结构特征: {len(structural_df)} 个文件")
        return structural_df
    else:
        print("⚠️  结构特征文件不存在，将跳过结构特征")
        return None


def prepare_features(df: pd.DataFrame, model_type: str, structural_df: pd.DataFrame = None) -> Tuple[np.ndarray, List[str]]:
    """
    准备特征，支持增强版本（包含结构特征）。
    返回特征矩阵 X 和特征名称列表 final_feature_cols。
    """
    # 基础特征列
    basic_feature_cols = [
        'modification_count', 'tfidf_score',
        'bge_similarity_max_chunk', 'bge_similarity_file_mean'
    ]

    # 若测试集已包含结构特征，则直接使用；否则尝试从 structural_df 合并
    existing_struct_cols = [col for col in df.columns if col.startswith('is_') and col != 'is_true_file']
    data = df.copy()
    if len(existing_struct_cols) > 0:
        structural_feature_cols = existing_struct_cols
    elif structural_df is not None:
        structural_feature_cols = [col for col in structural_df.columns if col.startswith('is_') and col != 'is_true_file']
        if len(structural_feature_cols) > 0:
            merged = data.merge(structural_df, on='file_name', how='left')
            for col in structural_feature_cols:
                merged[col] = merged[col].fillna(0.0)
            data = merged
        else:
            structural_feature_cols = []
    else:
        structural_feature_cols = []

    # 合并所有特征列
    feature_cols = basic_feature_cols + structural_feature_cols

    print(f"🔧 使用特征: {len(feature_cols)} 个")
    print(f"  基础特征: {len(basic_feature_cols)} 个")
    print(f"  结构特征: {len(structural_feature_cols)} 个")

    # 数值转换与组合特征
    data['modification_count'] = np.log1p(data['modification_count'].astype(float))
    data['bge_combo'] = data['bge_similarity_file_mean'] + 0.5 * data['bge_similarity_max_chunk']

    # 最终列并检查存在性
    final_feature_cols = feature_cols + ['bge_combo']
    missing = [c for c in final_feature_cols if c not in data.columns]
    if missing:
        raise KeyError(f"测试数据缺少必要特征列: {missing}")

    X = data[final_feature_cols].copy()
    print(f"  最终特征数: {len(final_feature_cols)} 个")
    return X.values.astype(float), final_feature_cols


def fusion_score(df: pd.DataFrame) -> np.ndarray:
    """计算粗召回融合分数"""
    bge_score = df['bge_similarity_file_mean'].astype(float)
    tfidf_score = df['tfidf_score'].astype(float)
    mod_score = np.log1p(df['modification_count'].astype(float))
    
    fusion = (W_FUSION_BGE * bge_score + 
              W_FUSION_TFIDF * tfidf_score + 
              W_FUSION_MOD * mod_score)
    
    return fusion.values


def calculate_mrr(df: pd.DataFrame, scores: np.ndarray) -> float:
    """计算标准 MRR（Mean Reciprocal Rank），与 K 无关"""
    df_temp = df.copy()
    df_temp['model_score'] = scores
    df_temp['is_true_file'] = df_temp['is_true_file'].apply(lambda x: 1 if x in ['TRUE', 'True', True, 1] else 0)

    all_mrr_scores = []
    for _, group in df_temp.groupby('bug_id'):
        group_sorted = group.sort_values('model_score', ascending=False)
        
        # **MRR 修复:** 重置索引以获得 0-based 排名
        group_ranked = group_sorted.reset_index(drop=True)
        
        true_file_indices = group_ranked[group_ranked['is_true_file'] == 1].index
        
        if len(true_file_indices) > 0:
            # 排名 (1-based) 是第一个真实文件的位置 + 1
            rank = true_file_indices[0] + 1 
            all_mrr_scores.append(1.0 / rank)
        else:
            all_mrr_scores.append(0.0) # 如果没有真实文件，贡献 MRR 0

    return np.mean(all_mrr_scores)


def evaluate_ranking_results(df: pd.DataFrame, scores: np.ndarray, k_list: List[int], mean_mrr: float) -> Dict:
    """评估排序结果"""
    df = df.copy()
    df['model_score'] = scores
    
    # 确保 is_true_file 是整数 1/0
    df['is_true_file'] = df['is_true_file'].apply(lambda x: 1 if x in ['TRUE', 'True', True, 1] else 0)
    
    total_bugs = df['bug_id'].nunique()
    
    # 调试信息：打印第一个Bug的预测分数和真实文件排名
    first_bug_id = df['bug_id'].iloc[0]
    first_group = df[df['bug_id'] == first_bug_id].sort_values('model_score', ascending=False).reset_index(drop=True)
    first_true_rank = (first_group['is_true_file'].eq(1).idxmax() + 1) if first_group['is_true_file'].sum() > 0 else -1

    print(f"🐞 调试 Bug ID: {first_bug_id}, 样本数: {len(first_group)}")
    print(f"   真实文件排名: {first_true_rank}")
    print(f"   Top 3 文件分数:\n{first_group[['file_name', 'model_score', 'is_true_file']].head(3).to_markdown(index=False)}")


    results = {}
    for k in k_list:
        hit_at_k = 0
        
        for _, group in df.groupby('bug_id'):
            # 按模型分数排序
            group_sorted = group.sort_values('model_score', ascending=False)
            
            # 检查前k个是否包含真实文件
            top_k_files = group_sorted.head(k)
            if (top_k_files['is_true_file'] == 1).any(): 
                hit_at_k += 1
        
        hit_at_k_rate = hit_at_k / total_bugs
        
        results[f'Hit@{k}'] = hit_at_k_rate
        # MRR 是与 K 无关的指标，统一赋值
        results[f'MRR@{k}'] = mean_mrr
        
        # 打印命中数量和总数
        print(f"  Hit@{k}: {hit_at_k_rate:.4f} ({hit_at_k}/{total_bugs})")
        print(f"  MRR@{k}: {mean_mrr:.4f}")
    
    return results


def analyze_feature_importance(model, feature_names: List[str]):
    """打印模型特征重要性，用于分析哪些特征是噪声。"""
    if hasattr(model, 'feature_importances_'):
        importance_df = pd.DataFrame({
            'Feature': feature_names,
            'Importance': model.feature_importances_
        }).sort_values(by='Importance', ascending=False)
        
        print("\n🔍 模型特征重要性分析 (Feature Importance)")
        print("-" * 50)
        
        # 打印 Top 10
        print("--- Top 10 最重要特征 (High Signal) ---")
        print(importance_df.head(10).to_markdown(index=False))
        
        # 打印 Bottom 5 (潜在干扰/噪声)
        print("\n--- Bottom 5 最不重要特征 (Potential Noise) ---")
        print(importance_df.tail(5).to_markdown(index=False))
        print("-" * 50)
    else:
        print("\n⚠️ 警告: 当前模型类型不支持 Feature Importance 分析。")


def main():
    """主函数"""
    print("🚀 开始评估增强模型")
    print("=" * 60)
    
    # 加载模型
    print("📂 加载模型...")
    model, model_type = load_best_model()
    print(f"  模型类型: {model_type}")
    
    # 加载结构特征
    print("\n📂 加载结构特征...")
    structural_df = load_structural_features()
    
    # 加载测试数据
    print("\n📂 加载测试数据...")
    df = pd.read_csv(TEST_CSV)
    print(f"  测试数据: {len(df)} 个样本")
    print(f"  Bug数量: {df['bug_id'].nunique()} 个")
    
    # 准备特征
    # 🌟 捕获特征名称列表
    print("\n🔧 准备特征...")
    X, feature_names = prepare_features(df, model_type, structural_df)
    
    # 预测
    print("\n🔮 模型预测...")
    scores = model.predict(X)
    
    # 🌟 执行特征重要性分析
    analyze_feature_importance(model, feature_names)

    # 可选：粗召回预过滤 (保持不变)
    if USE_PREFILTER:
        # ... 预过滤逻辑保持不变 ...
        pass
    
    # 可选：分数融合 (已禁用)
    if USE_SCORE_BLEND:
        print(f"\n🤖 使用 RRF (k={RRF_K}) 融合模型分数与粗召回分数...")
        # ... RRF 融合逻辑保持不变 ...
        pass
    
    # 提前计算正确的 MRR 值
    mean_mrr = calculate_mrr(df, scores)

    # 评估结果
    print("\n📊 评估结果...")
    results = evaluate_ranking_results(df, scores, K_LIST, mean_mrr)
    
    # 保存结果
    print(f"\n💾 保存结果...")
    
    # 保存详细结果
    with open(OUT_SUMMARY, 'w', encoding='utf-8') as f:
        json.dump({
            'model_type': model_type,
            'use_structural_features': structural_df is not None,
            'use_prefilter': USE_PREFILTER,
            'use_score_blend': USE_SCORE_BLEND,
            'results': results
        }, f, indent=2, ensure_ascii=False)
    
    # 保存Top-10结果
    df['model_score'] = scores
    # 确保 is_true_file 是整数 1/0
    df['is_true_file'] = df['is_true_file'].apply(lambda x: 1 if x in ['TRUE', 'True', True, 1] else 0) 
    
    top10_results = []
    for bug_id, group in df.groupby('bug_id'):
        group_sorted = group.sort_values('model_score', ascending=False)
        top10 = group_sorted.head(10)
        for idx, (_, row) in enumerate(top10.iterrows()):
            top10_results.append({
                'bug_id': bug_id,
                'rank': idx + 1,
                'file_name': row['file_name'],
                # 这里的 is_true_file 已经是 1/0
                'is_true_file': row['is_true_file'], 
                'model_score': row['model_score']
            })
    
    pd.DataFrame(top10_results).to_csv(OUT_TOPN, index=False)
    
    print(f"  ✅ 结果已保存: {OUT_SUMMARY}")
    print(f"  ✅ Top-10结果已保存: {OUT_TOPN}")
    
    print("\n🎉 增强模型评估完成!")


if __name__ == "__main__":
    main()
