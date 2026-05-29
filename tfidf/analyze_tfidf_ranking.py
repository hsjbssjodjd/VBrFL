#tfidf 缺陷定位排序分析
#统计Top-K命中情况
#统计匹配和未匹配的bug统计
#统计最佳排名统计
#统计排名最差的几个bug
#统计匹配和未匹配的bug统计
#统计最佳排名统计
#统计排名最差的几个bug
import pandas as pd
import os

def split_files(files_str):
    """分割文件字符串，支持逗号和分号分隔"""
    if pd.isna(files_str) or not files_str:
        return []
    
    # 先按分号分割，再按逗号分割
    files = []
    for part in str(files_str).split(';'):
        files.extend(part.split(','))
    
    # 清理空格
    files = [f.strip() for f in files if f.strip()]
    return files

def analyze_tfidf_ranking():
    """分析TF-IDF排序效果"""
    
    # 读取真实标签
    train_labels = pd.read_csv(r"E:\Averilog\code\data\iverilog_train.csv")
    val_labels = pd.read_csv(r"E:\Averilog\code\data\iverilog_val.csv")
    test_labels = pd.read_csv(r"E:\Averilog\code\data\iverilog_test.csv")
    
    # 读取TF-IDF特征
    train_tfidf = pd.read_csv(r"E:\Averilog\code\tfidf\tfidf_features_train_improved.csv")
    val_tfidf = pd.read_csv(r"E:\Averilog\code\tfidf\tfidf_features_val_improved.csv")
    test_tfidf = pd.read_csv(r"E:\Averilog\code\tfidf\tfidf_features_test_improved.csv")
    
    print("=== TF-IDF缺陷定位排序分析 ===\n")
    
    # 分析训练集
    print("📊 训练集分析:")
    analyze_split_ranking(train_tfidf, train_labels, "训练集")
    
    print("\n" + "="*60 + "\n")
    
    # 分析验证集
    print("📊 验证集分析:")
    analyze_split_ranking(val_tfidf, val_labels, "验证集")
    
    print("\n" + "="*60 + "\n")
    
    # 分析测试集
    print("📊 测试集分析:")
    analyze_split_ranking(test_tfidf, test_labels, "测试集")

def analyze_split_ranking(tfidf_df, labels_df, split_name):
    """分析单个数据集的排序效果"""
    
    # 创建真实标签字典
    true_files = {}
    for _, row in labels_df.iterrows():
        bug_id = str(row['issue_id'])
        files = split_files(row['files'])
        true_files[bug_id] = files
    
    print(f"  {split_name}总bug数: {len(true_files)}")
    
    # 按bug分组分析
    grouped = tfidf_df.groupby('bug_id')
    
    # 统计不同Top-K的命中情况
    Ks = [1, 3, 5, 10, 20, 50, 100, 150, 200, 300]
    hit_counts = {k: 0 for k in Ks}
    total_correct_files = 0
    total_true_files = 0
    
    # 存储每个bug的排名信息
    bug_rankings = []
    matched_bugs = set()
    unmatched_bugs = set()
    
    for bug_id, group in grouped:
        bug_id_str = str(bug_id)
        true_file_list = true_files.get(bug_id_str, [])
        
        if not true_file_list:
            unmatched_bugs.add(bug_id_str)
            continue
            
        # 按TF-IDF分数排序
        sorted_group = group.sort_values('tfidf_score', ascending=False).reset_index(drop=True)
        
        # 找到每个真实文件在排序中的位置
        file_ranks = {}
        for i, (_, row) in enumerate(sorted_group.iterrows()):
            pred_file = row['file_name']
            tfidf_score = row['tfidf_score']
            
            # 检查是否匹配真实文件
            for true_file in true_file_list:
                if (pred_file == true_file or 
                    pred_file.endswith(true_file) or 
                    true_file in pred_file):
                    if true_file not in file_ranks:
                        file_ranks[true_file] = {
                            'rank': i + 1,
                            'score': tfidf_score,
                            'predicted_file': pred_file
                        }
        
        # 统计Top-K命中
        for k in Ks:
            if any(rank_info['rank'] <= k for rank_info in file_ranks.values()):
                hit_counts[k] += 1
        
        # 记录排名信息
        if file_ranks:
            best_rank = min(rank_info['rank'] for rank_info in file_ranks.values())
            best_score = max(rank_info['score'] for rank_info in file_ranks.values())
            bug_rankings.append({
                'bug_id': bug_id_str,
                'best_rank': best_rank,
                'best_score': best_score,
                'true_files': true_file_list,
                'file_ranks': file_ranks
            })
            matched_bugs.add(bug_id_str)
            total_correct_files += len(file_ranks)
        else:
            unmatched_bugs.add(bug_id_str)
        
        total_true_files += len(true_file_list)
    
    # 输出Top-K统计
    print(f"  Top-K命中统计:")
    for k in Ks:
        hit_rate = hit_counts[k] / len(true_files) * 100 if true_files else 0
        print(f"    Top-{k:3d}: {hit_counts[k]:2d}/{len(true_files)} bugs ({hit_rate:5.1f}%)")
    
    # 输出最佳排名统计
    if bug_rankings:
        best_ranks = [br['best_rank'] for br in bug_rankings]
        avg_rank = sum(best_ranks) / len(best_ranks)
        median_rank = sorted(best_ranks)[len(best_ranks)//2]
        
        print(f"\n  排名统计:")
        print(f"    平均最佳排名: {avg_rank:.1f}")
        print(f"    中位数排名: {median_rank}")
        print(f"    最佳排名: {min(best_ranks)}")
        print(f"    最差排名: {max(best_ranks)}")
    
    # 显示前10个最佳排名的bug
    print(f"\n  前10个最佳排名:")
    sorted_rankings = sorted(bug_rankings, key=lambda x: x['best_rank'])
    for i, br in enumerate(sorted_rankings[:10]):
        print(f"    {i+1:2d}. Bug {br['bug_id']}: 排名 {br['best_rank']:3d}, 分数 {br['best_score']:.4f}")
        print(f"        真实文件: {', '.join(br['true_files'])}")
        for true_file, rank_info in br['file_ranks'].items():
            print(f"        匹配: {rank_info['predicted_file']} (排名 {rank_info['rank']})")
    
    # 显示排名最差的几个bug
    print(f"\n  排名最差的5个bug:")
    worst_rankings = sorted(bug_rankings, key=lambda x: x['best_rank'], reverse=True)[:5]
    for i, br in enumerate(worst_rankings):
        print(f"    {i+1}. Bug {br['bug_id']}: 排名 {br['best_rank']:3d}, 分数 {br['best_score']:.4f}")
        print(f"        真实文件: {', '.join(br['true_files'])}")
    
    # 输出匹配和未匹配的bug统计
    print(f"\n  匹配统计:")
    print(f"    匹配到的bug数: {len(matched_bugs)}/{len(true_files)} ({len(matched_bugs)/len(true_files)*100:.1f}%)")
    print(f"    未匹配的bug数: {len(unmatched_bugs)}/{len(true_files)} ({len(unmatched_bugs)/len(true_files)*100:.1f}%)")
    
    if matched_bugs:
        print(f"    匹配到的bug编号: {sorted(matched_bugs)}")
    
    if unmatched_bugs:
        print(f"    未匹配的bug编号: {sorted(unmatched_bugs)}")
        print(f"    未匹配bug的详细信息:")
        for bug_id in sorted(unmatched_bugs):
            true_file_list = true_files.get(bug_id, [])
            print(f"      Bug {bug_id}: {', '.join(true_file_list)}")

if __name__ == "__main__":
    analyze_tfidf_ranking()
