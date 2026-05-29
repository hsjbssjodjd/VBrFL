import os
import pandas as pd
from typing import List, Dict

# --- 配置参数 ---
# 你的排名结果 CSV 文件路径
#RANKING_CSV_PATH = "llm_ranking_results/bug_ranking_results_global_test.csv"

# 原始数据集 CSV 文件路径，用于获取真实的Bug文件列表
# 请根据你的实际情况修改这个路径
#SOURCE_DATA_CSV_PATH = "/media/oscar6/bigdisk/wkb/code/data/iverilog_test.csv"
RANKING_CSV_PATH = "/media/oscar6/6F682A90B86D8F9F2/wkb/code/data_Verilator/llm_ranking_results/bug_ranking_results_global_test.csv"
SOURCE_DATA_CSV_PATH = "/media/oscar6/6F682A90B86D8F9F2/wkb/code/data_Verilator/Verilator_test.csv"
# 评估的K值列表
K_LIST = [1, 3, 5, 10, 20, 50, 100,150,200]

def normalize_path(path: str) -> str:
    """标准化文件路径，将反斜杠替换为斜杠。"""
    return path.replace("\\", "/")

def get_true_bug_files(source_df: pd.DataFrame, issue_id: int) -> List[str]:
    """从原始数据集中获取某个Bug的真实文件列表。"""
    row = source_df[source_df['issue_id'] == issue_id]
    if not row.empty:
        # 'files'列可能包含多个用分号分隔的路径
        files_str = row['files'].iloc[0]
        # 清除首尾空格，并按分号或逗号分隔
        files_list = [normalize_path(f.strip()) for f in files_str.replace(",", ";").split(";") if f.strip()]
        return files_list
    return []

def evaluate_top_k(ranking_df: pd.DataFrame, source_df: pd.DataFrame) -> Dict:
    """执行Top-K评估并计算MRR，同时记录命中的Bug ID。"""
    results = {k: 0 for k in K_LIST}
    hit_bug_ids = {k: [] for k in K_LIST}  # 新增：用于记录命中的Bug ID
    mrr_list = []
    total_bugs = 0
    
    # 按Bug ID分组，确保每个Bug只处理一次
    grouped = ranking_df.groupby('issue_id')
    
    for issue_id, group in grouped:
        total_bugs += 1
        
        # 获取真实Bug文件，并进行路径标准化
        true_files = set(get_true_bug_files(source_df, issue_id))
        
        # 确保排名字段是数字类型
        group = group.copy()
        group['rank'] = pd.to_numeric(group['rank'], errors='coerce')
        
        # 排除无效排名，并按排名升序排序
        group = group.dropna(subset=['rank']).sort_values('rank')
        
        # 评估Hit@K并记录命中的Bug ID
        for k in K_LIST:
            top_k_files = set(normalize_path(f) for f in group['file_name'].head(k))
            if not top_k_files.isdisjoint(true_files):
                results[k] += 1
                hit_bug_ids[k].append(issue_id)  # 记录命中的Bug ID
        
        # 计算MRR
        mrr_score = 0
        found = False
        for _, row in group.iterrows():
            if normalize_path(row['file_name']) in true_files:
                mrr_score = 1.0 / row['rank']
                found = True
                break
        mrr_list.append(mrr_score)
        
    summary = {
        'total_bugs': total_bugs,
        'hit_counts': {k: count for k, count in results.items()},
        'hit_ratios': {k: (count / total_bugs) for k, count in results.items()},
        'mean_reciprocal_rank': sum(mrr_list) / len(mrr_list) if mrr_list else 0,
        'hit_bug_ids': hit_bug_ids  # 新增：将命中的Bug ID列表包含在返回结果中
    }
    
    return summary

def main():
    if not os.path.exists(RANKING_CSV_PATH):
        print(f"错误: 未找到排名结果文件: {RANKING_CSV_PATH}")
        return
    if not os.path.exists(SOURCE_DATA_CSV_PATH):
        print(f"错误: 未找到原始数据集文件: {SOURCE_DATA_CSV_PATH}")
        return

    print("--- 正在加载数据并进行评估 ---")
    ranking_df = pd.read_csv(RANKING_CSV_PATH)
    source_df = pd.read_csv(SOURCE_DATA_CSV_PATH)
    
    evaluation_summary = evaluate_top_k(ranking_df, source_df)
    
    print("\n--- 评估结果 ---")
    print(f"处理的Bug总数: {evaluation_summary['total_bugs']}")
    print(f"平均倒数排名 (MRR): {evaluation_summary['mean_reciprocal_rank']:.4f}")
    
    print("\n命中率 (Hit@K):")
    for k, ratio in evaluation_summary['hit_ratios'].items():
        print(f"  Hit@{k}: {ratio:.4f}")

    print("\n命中总数和Bug ID列表:")
    for k, count in evaluation_summary['hit_counts'].items():
        print(f"  Hit@{k} 命中 {count} 个 Bug")
        print(f"    Bug ID: {evaluation_summary['hit_bug_ids'][k]}")
        
    print("\n--- 完成 ---")

if __name__ == "__main__":
    main()
