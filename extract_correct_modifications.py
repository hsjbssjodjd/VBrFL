import pandas as pd
import os
import subprocess
import json

def extract_correct_modifications():
    """提取正确的文件修改次数（从项目开始到commit_id为止）"""
    
    print("=== 提取正确的文件修改次数 ===")
    
    # 路径配置
    git_repo = r"E:\Averilog\BugFileBR\BugFileBR\iverilog"
    organized_data = pd.read_csv(r"E:\Averilog\code\data\Iverilog_Bug_organized.csv")
    
    print(f"Git仓库: {git_repo}")
    print(f"Bug记录数: {len(organized_data)}")
    
    # 切换到Git仓库目录
    original_dir = os.getcwd()
    os.chdir(git_repo)
    
    try:
        # 提取每个bug的文件修改次数
        all_modifications = {}
        
        for i, row in organized_data.iterrows():
            bug_id = str(row['issue_id'])
            commit_id = str(row['commit_id'])
            files_str = str(row['files'])
            
            print(f"处理Bug {bug_id} (Commit: {commit_id})...")
            
            # 获取该commit的文件修改次数
            modifications = get_file_modifications_to_commit(commit_id)
            
            if modifications:
                all_modifications[bug_id] = {
                    'commit_id': commit_id,
                    'modifications': modifications,
                    'true_files': parse_files(files_str)
                }
                print(f"  找到 {len(modifications)} 个文件的修改记录")
            else:
                print(f"  未找到修改记录")
        
        # 保存结果
        output_file = r"E:\Averilog\code\data\correct_git_modifications.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_modifications, f, indent=2, ensure_ascii=False)
        
        print(f"\n=== 提取完成 ===")
        print(f"成功提取 {len(all_modifications)} 个bug的修改数据")
        print(f"保存到: {output_file}")
        
        return all_modifications
        
    finally:
        os.chdir(original_dir)

def get_file_modifications_to_commit(commit_id):
    """获取从项目开始到指定commit为止的文件修改次数"""
    try:
        # 获取该commit修改的文件列表
        cmd = ['git', 'show', '--name-only', '--pretty=format:', commit_id]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"    警告: 无法获取commit {commit_id} 的信息")
            return {}
        
        modified_files = {}
        for line in result.stdout.strip().split('\n'):
            if line.strip() and line.endswith(('.c', '.cc', '.cpp')):
                file_path = line.strip()
                
                # 获取该文件从项目开始到该commit的修改次数
                count_cmd = ['git', 'rev-list', '--count', f'{commit_id}', '--', file_path]
                count_result = subprocess.run(count_cmd, capture_output=True, text=True)
                
                if count_result.returncode == 0:
                    modification_count = int(count_result.stdout.strip())
                    modified_files[file_path] = modification_count
                    print(f"    {file_path}: {modification_count} 次修改")
                else:
                    modified_files[file_path] = 1
                    print(f"    {file_path}: 1 次修改 (默认)")
        
        return modified_files
        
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

def build_simple_file_pairs():
    """构建简化的文件对数据集"""
    
    print("\n=== 构建简化的文件对数据集 ===")
    
    # 读取Git修改数据
    git_data_file = r"E:\Averilog\code\data\correct_git_modifications.json"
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
    output_file = r"E:\Averilog\code\data\simple_file_pairs.csv"
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"\n=== 简化文件对数据集构建完成 ===")
    print(f"总文件对数: {len(df)}")
    print(f"Bug数量: {df['bug_id'].nunique()}")
    print(f"文件数量: {df['file_name'].nunique()}")
    print(f"正样本数: {df['is_true_file'].sum()}")
    print(f"负样本数: {(~df['is_true_file']).sum()}")
    print(f"有修改次数的文件对数: {(df['modification_count'] > 0).sum()}")
    print(f"输出文件: {output_file}")
    
    # 显示统计信息
    print(f"\n=== 统计信息 ===")
    print(f"正样本比例: {df['is_true_file'].mean()*100:.2f}%")
    print(f"平均修改次数: {df['modification_count'].mean():.2f}")
    print(f"最大修改次数: {df['modification_count'].max()}")
    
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
    # 第一步：提取正确的Git修改次数
    git_data = extract_correct_modifications()
    
    # 第二步：构建简化的文件对数据集
    if git_data:
        file_pairs_df = build_simple_file_pairs()

