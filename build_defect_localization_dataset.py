import pandas as pd
import os
import subprocess
import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import glob

def build_file_pairs_dataset():
    """构建文件对数据集"""
    
    print("=== 构建文件对数据集 ===")
    
    # 读取整理后的数据集
    organized_data = pd.read_csv(r"E:\Averilog\code\data\Iverilog_Bug_organized.csv")
    
    # 读取Git修改数据
    git_data_file = r"E:\Averilog\code\data\git_modifications.json"
    if not os.path.exists(git_data_file):
        print("错误: 未找到Git修改数据文件")
        return
    
    with open(git_data_file, 'r', encoding='utf-8') as f:
        git_modifications = json.load(f)
    
    # 获取所有源代码文件
    source_dir = r"E:\Averilog\iverilog_cpp_files"
    source_files = get_source_files(source_dir)
    
    print(f"源代码文件数: {len(source_files)}")
    print(f"Bug记录数: {len(organized_data)}")
    
    # 构建文件对
    file_pairs = []
    
    for _, bug_row in organized_data.iterrows():
        bug_id = str(bug_row['issue_id'])
        commit_id = str(bug_row['commit_id'])
        message = str(bug_row['message'])
        
        # 获取该bug的修改数据
        bug_data = git_modifications.get(bug_id, {})
        modifications = bug_data.get('modifications', {})
        true_files = bug_data.get('true_files', [])
        
        print(f"处理Bug {bug_id}: {len(true_files)} 个真实错误文件")
        
        # 为每个源代码文件创建配对
        for source_file in source_files:
            rel_path = os.path.relpath(source_file, source_dir)
            
            # 判断是否为真实错误文件
            is_true_file = is_matching_file(rel_path, true_files)
            
            # 获取修改次数
            modification_count = modifications.get(rel_path, 0)
            
            file_pair = {
                'bug_id': bug_id,
                'file_name': rel_path,
                'is_true_file': is_true_file,
                'modification_count': modification_count,
                'commit_id': commit_id,
                'message': message
            }
            
            file_pairs.append(file_pair)
    
    # 保存文件对数据集
    df = pd.DataFrame(file_pairs)
    output_file = r"E:\Averilog\code\data\file_pairs_dataset.csv"
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"\n=== 文件对数据集构建完成 ===")
    print(f"总文件对数: {len(df)}")
    print(f"Bug数量: {df['bug_id'].nunique()}")
    print(f"文件数量: {df['file_name'].nunique()}")
    print(f"正样本数: {df['is_true_file'].sum()}")
    print(f"负样本数: {(~df['is_true_file']).sum()}")
    print(f"正样本比例: {df['is_true_file'].mean()*100:.2f}%")
    print(f"输出文件: {output_file}")
    
    return df

def extract_code_from_commit(commit_id, file_path):
    """从指定commit中提取文件内容"""
    try:
        # 切换到Git仓库目录
        git_repo = r"E:\Averilog\BugFileBR\BugFileBR\iverilog"
        original_dir = os.getcwd()
        os.chdir(git_repo)
        
        try:
            # 获取指定commit中的文件内容
            cmd = ['git', 'show', f'{commit_id}:{file_path}']
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                return result.stdout
            else:
                print(f"    警告: 无法获取文件 {file_path} 在commit {commit_id} 中的内容")
                return None
                
        finally:
            os.chdir(original_dir)
            
    except Exception as e:
        print(f"    错误: 提取文件 {file_path} 内容失败: {e}")
        return None

def build_tfidf_features():
    """构建TF-IDF特征"""
    
    print("\n=== 构建TF-IDF特征 ===")
    
    # 读取文件对数据集
    df = pd.read_csv(r"E:\Averilog\code\data\file_pairs_dataset.csv")
    
    # 读取整理后的数据集
    organized_data = pd.read_csv(r"E:\Averilog\code\data\Iverilog_Bug_organized.csv")
    
    # 创建bug报告文本
    bug_reports = {}
    for _, row in organized_data.iterrows():
        bug_id = str(row['issue_id'])
        message = str(row['message'])
        bug_reports[bug_id] = message
    
    # 获取所有唯一的文件
    unique_files = df['file_name'].unique()
    print(f"唯一文件数: {len(unique_files)}")
    
    # 提取代码内容并构建TF-IDF特征
    tfidf_features = []
    
    for i, (_, row) in enumerate(df.iterrows()):
        if i % 100 == 0:
            print(f"处理进度: {i}/{len(df)}")
        
        bug_id = row['bug_id']
        file_name = row['file_name']
        commit_id = row['commit_id']
        
        # 获取bug报告文本
        bug_report = bug_reports.get(bug_id, "")
        
        # 从commit中提取代码内容
        code_content = extract_code_from_commit(commit_id, file_name)
        
        if code_content:
            # 构建特征
            feature = {
                'bug_id': bug_id,
                'file_name': file_name,
                'is_true_file': row['is_true_file'],
                'modification_count': row['modification_count'],
                'commit_id': commit_id,
                'bug_report': bug_report,
                'code_content': code_content
            }
            tfidf_features.append(feature)
        else:
            print(f"  跳过文件: {file_name} (无法提取代码内容)")
    
    # 保存TF-IDF特征数据
    tfidf_df = pd.DataFrame(tfidf_features)
    output_file = r"E:\Averilog\code\data\tfidf_features_dataset.csv"
    tfidf_df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"\n=== TF-IDF特征构建完成 ===")
    print(f"有效文件对数: {len(tfidf_df)}")
    print(f"正样本数: {tfidf_df['is_true_file'].sum()}")
    print(f"负样本数: {(~tfidf_df['is_true_file']).sum()}")
    print(f"输出文件: {output_file}")
    
    return tfidf_df

def calculate_tfidf_similarity():
    """计算TF-IDF相似度"""
    
    print("\n=== 计算TF-IDF相似度 ===")
    
    # 读取TF-IDF特征数据
    df = pd.read_csv(r"E:\Averilog\code\data\tfidf_features_dataset.csv")
    
    # 准备文本数据
    bug_reports = df['bug_report'].fillna('').astype(str)
    code_contents = df['code_content'].fillna('').astype(str)
    
    # 构建TF-IDF向量化器
    vectorizer = TfidfVectorizer(
        max_features=1000,
        stop_words='english',
        ngram_range=(1, 2),
        min_df=2
    )
    
    # 训练向量化器
    all_texts = pd.concat([bug_reports, code_contents])
    vectorizer.fit(all_texts)
    
    # 转换文本为向量
    bug_vectors = vectorizer.transform(bug_reports)
    code_vectors = vectorizer.transform(code_contents)
    
    # 计算余弦相似度
    similarities = []
    for i in range(len(df)):
        similarity = cosine_similarity(
            bug_vectors[i:i+1], 
            code_vectors[i:i+1]
        )[0][0]
        similarities.append(similarity)
    
    # 添加相似度特征
    df['tfidf_similarity'] = similarities
    
    # 保存结果
    output_file = r"E:\Averilog\code\data\file_pairs_with_tfidf.csv"
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"\n=== TF-IDF相似度计算完成 ===")
    print(f"平均相似度: {np.mean(similarities):.4f}")
    print(f"最大相似度: {np.max(similarities):.4f}")
    print(f"最小相似度: {np.min(similarities):.4f}")
    print(f"输出文件: {output_file}")
    
    return df

def get_source_files(source_dir):
    """获取所有源代码文件"""
    exts = [".c", ".cc", ".cpp"]
    files = []
    
    for ext in exts:
        pattern = os.path.join(source_dir, f"**/*{ext}")
        files.extend(glob.glob(pattern, recursive=True))
    
    return files

def is_matching_file(file_path, true_files):
    """判断文件是否匹配真实错误文件"""
    if not true_files:
        return False
    
    file_path = file_path.replace('/', '\\')
    
    for true_file in true_files:
        true_file = true_file.replace('/', '\\')
        
        if (file_path == true_file or
            file_path.endswith(true_file) or
            true_file in file_path or
            os.path.basename(file_path) == os.path.basename(true_file)):
            return True
    
    return False

def analyze_dataset_statistics():
    """分析数据集统计信息"""
    
    print("\n=== 数据集统计信息 ===")
    
    # 读取最终数据集
    df = pd.read_csv(r"E:\Averilog\code\data\file_pairs_with_tfidf.csv")
    
    print(f"总文件对数: {len(df)}")
    print(f"Bug数量: {df['bug_id'].nunique()}")
    print(f"文件数量: {df['file_name'].nunique()}")
    print(f"正样本数: {df['is_true_file'].sum()}")
    print(f"负样本数: {(~df['is_true_file']).sum()}")
    print(f"正样本比例: {df['is_true_file'].mean()*100:.2f}%")
    
    print(f"\n=== 特征统计 ===")
    print(f"修改次数统计:")
    print(f"  平均: {df['modification_count'].mean():.2f}")
    print(f"  最大: {df['modification_count'].max()}")
    print(f"  有修改的文件对数: {(df['modification_count'] > 0).sum()}")
    
    print(f"\nTF-IDF相似度统计:")
    print(f"  平均: {df['tfidf_similarity'].mean():.4f}")
    print(f"  最大: {df['tfidf_similarity'].max():.4f}")
    print(f"  最小: {df['tfidf_similarity'].min():.4f}")
    
    # 按正负样本分析
    positive_samples = df[df['is_true_file'] == True]
    negative_samples = df[df['is_true_file'] == False]
    
    print(f"\n=== 正负样本对比 ===")
    print(f"正样本修改次数平均: {positive_samples['modification_count'].mean():.2f}")
    print(f"负样本修改次数平均: {negative_samples['modification_count'].mean():.2f}")
    print(f"正样本TF-IDF相似度平均: {positive_samples['tfidf_similarity'].mean():.4f}")
    print(f"负样本TF-IDF相似度平均: {negative_samples['tfidf_similarity'].mean():.4f}")

if __name__ == "__main__":
    # 第一步：构建文件对数据集
    file_pairs_df = build_file_pairs_dataset()
    
    # 第二步：构建TF-IDF特征
    if file_pairs_df is not None:
        tfidf_df = build_tfidf_features()
        
        # 第三步：计算TF-IDF相似度
        if tfidf_df is not None:
            final_df = calculate_tfidf_similarity()
            
            # 第四步：分析统计信息
            if final_df is not None:
                analyze_dataset_statistics()

