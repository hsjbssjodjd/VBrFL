import pandas as pd
import os
import subprocess
import json
from datetime import datetime

def extract_git_modifications():
    """从原始代码仓库提取文件修改次数"""
    
    print("=== 从Git仓库提取文件修改次数 ===")
    
    # 路径配置
    git_repo = r"E:\Averilog\BugFileBR\BugFileBR\iverilog"
    organized_data = pd.read_csv(r"E:\Averilog\code\data\Iverilog_Bug_organized.csv")
    
    print(f"Git仓库: {git_repo}")
    print(f"Bug记录数: {len(organized_data)}")
    
    # 检查Git仓库是否存在
    if not os.path.exists(git_repo):
        print(f"错误: Git仓库不存在 - {git_repo}")
        return
    
    # 切换到Git仓库目录
    original_dir = os.getcwd()
    os.chdir(git_repo)
    
    try:
        # 验证Git仓库
        result = subprocess.run(['git', 'status'], capture_output=True, text=True)
        if result.returncode != 0:
            print("错误: 不是有效的Git仓库")
            return
        
        print("Git仓库验证成功")
        
        # 提取每个bug的文件修改次数
        all_modifications = {}
        
        for i, row in organized_data.iterrows():
            bug_id = str(row['issue_id'])
            commit_id = str(row['commit_id'])
            files_str = str(row['files'])
            
            print(f"处理Bug {bug_id} (Commit: {commit_id})...")
            
            # 获取所有源代码文件的修改次数
            modifications = get_all_source_files_modifications(commit_id)
            
            if modifications:
                all_modifications[bug_id] = {
                    'commit_id': commit_id,
                    'modifications': modifications,
                    'true_files': parse_files(files_str)
                }
                modified_count = sum(1 for count in modifications.values() if count > 0)
                print(f"  找到 {modified_count}/{len(modifications)} 个文件有修改记录")
            else:
                print(f"  未找到修改记录")
        
        # 保存结果
        output_file = r"E:\Averilog\code\data\git_modifications.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_modifications, f, indent=2, ensure_ascii=False)
        
        print(f"\n=== 提取完成 ===")
        print(f"成功提取 {len(all_modifications)} 个bug的修改数据")
        print(f"保存到: {output_file}")
        
        # 统计信息
        total_files = sum(len(data['modifications']) for data in all_modifications.values())
        print(f"总文件修改记录数: {total_files}")
        
        return all_modifications
        
    finally:
        # 恢复原始目录
        os.chdir(original_dir)

def get_all_source_files_modifications(commit_id):
    """获取所有源代码文件从项目开始到指定commit为止的修改次数"""
    try:
        # 获取所有源代码文件列表
        source_dir = r"E:\Averilog\iverilog_cpp_files"
        source_files = get_source_files(source_dir)
        
        print(f"    获取 {len(source_files)} 个源代码文件的修改次数...")
        
        all_modifications = {}
        
        for source_file in source_files:
            # 获取相对路径
            rel_path = os.path.relpath(source_file, source_dir)
            
            try:
                # 统计该文件从项目开始到该commit的修改次数
                count_cmd = ['git', 'rev-list', '--count', f'{commit_id}', '--', rel_path]
                count_result = subprocess.run(count_cmd, capture_output=True, text=True)
                
                if count_result.returncode == 0:
                    modification_count = int(count_result.stdout.strip())
                    all_modifications[rel_path] = modification_count
                    if modification_count > 0:
                        print(f"    {rel_path}: {modification_count} 次修改")
                else:
                    # 如果rev-list失败，尝试使用log命令
                    log_cmd = ['git', 'log', '--oneline', f'{commit_id}', '--', rel_path]
                    log_result = subprocess.run(log_cmd, capture_output=True, text=True)
                    
                    if log_result.returncode == 0:
                        commit_count = len([line for line in log_result.stdout.split('\n') if line.strip()])
                        all_modifications[rel_path] = commit_count
                        if commit_count > 0:
                            print(f"    {rel_path}: {commit_count} 次修改 (log方法)")
                    else:
                        all_modifications[rel_path] = 0
                        
            except Exception as e:
                print(f"    警告: 获取文件 {rel_path} 修改次数失败: {e}")
                all_modifications[rel_path] = 0
        
        # 统计有修改记录的文件数
        modified_count = sum(1 for count in all_modifications.values() if count > 0)
        print(f"    总计: {modified_count}/{len(source_files)} 个文件有修改记录")
        
        return all_modifications
        
    except Exception as e:
        print(f"    错误: 获取commit {commit_id} 修改信息失败: {e}")
        return {}

def parse_files(files_str):
    """解析文件字符串"""
    if pd.isna(files_str) or files_str == 'nan':
        return []
    
    files = []
    for part in str(files_str).split(';'):
        files.extend(part.split(','))
    
    files = [f.strip().replace('/', '\\') for f in files if f.strip()]
    return files

def build_file_pairs_with_modifications():
    """构建包含修改次数的文件对数据集"""
    
    print("\n=== 构建文件对数据集 ===")
    
    # 读取Git修改数据
    git_data_file = r"E:\Averilog\code\data\git_modifications.json"
    if not os.path.exists(git_data_file):
        print("错误: 未找到Git修改数据文件")
        return
    
    with open(git_data_file, 'r', encoding='utf-8') as f:
        git_modifications = json.load(f)
    
    # 读取整理后的数据集
    organized_data = pd.read_csv(r"E:\Averilog\code\data\Iverilog_Bug_organized.csv")
    
    # 获取源代码文件列表
    source_dir = r"E:\Averilog\iverilog_cpp_files"
    source_files = get_source_files(source_dir)
    
    print(f"源代码文件数: {len(source_files)}")
    
    # 构建文件对
    file_pairs = []
    
    for _, bug_row in organized_data.iterrows():
        bug_id = str(bug_row['issue_id'])
        files_str = str(bug_row['files'])
        message = str(bug_row['message'])
        commit_id = str(bug_row['commit_id'])
        
        # 获取该bug的修改数据
        bug_data = git_modifications.get(bug_id, {})
        modifications = bug_data.get('modifications', {})
        true_files = bug_data.get('true_files', [])
        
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
                'commit_id': commit_id
            }
            
            file_pairs.append(file_pair)
    
    # 保存文件对数据集
    df = pd.DataFrame(file_pairs)
    output_file = r"E:\Averilog\code\data\file_pairs_with_modifications.csv"
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"\n=== 文件对数据集构建完成 ===")
    print(f"总文件对数: {len(df)}")
    print(f"Bug数量: {df['bug_id'].nunique()}")
    print(f"文件数量: {df['file_name'].nunique()}")
    print(f"正样本数: {df['is_true_file'].sum()}")
    print(f"负样本数: {(~df['is_true_file']).sum()}")
    print(f"有修改次数的文件对数: {(df['modification_count'] > 0).sum()}")
    print(f"输出文件: {output_file}")
    
    return df

def get_source_files(source_dir):
    """获取所有源代码文件"""
    import glob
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

if __name__ == "__main__":
    # 第一步：提取Git修改次数
    git_data = extract_git_modifications()
    
    # 第二步：构建文件对数据集
    if git_data:
        file_pairs_df = build_file_pairs_with_modifications()
