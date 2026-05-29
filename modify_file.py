import pandas as pd
import os
import subprocess
import json

# ========== 路径配置 ==========
GIT_REPO = r"E:\Averilog\BugFileBR\BugFileBR\iverilog"   # 原始 Git 仓库
FILTERED_DIR = r"E:\Averilog\iverilog_cpp_files"         # 筛选后的源代码文件目录
BUG_DATA_FILE = r"E:\Averilog\code\data\Iverilog_Bug_organized.csv"
OUTPUT_JSON = r"E:\Averilog\code\git_modifications.json"
OUTPUT_CSV = r"E:\Averilog\code\file_pairs_with_modifications.csv"


# ========== 核心函数 ==========

def get_filtered_source_files(repo_dir, filtered_dir):
    """
    获取筛选目录里的文件清单，并映射到Git仓库路径
    :param repo_dir: Git仓库目录
    :param filtered_dir: 筛选后的文件目录
    :return: [(filtered_file, rel_path_in_repo), ...]
    """
    import glob
    exts = [".c", ".cc", ".cpp"]
    filtered_files = []

    for ext in exts:
        pattern = os.path.join(filtered_dir, f"**/*{ext}")
        filtered_files.extend(glob.glob(pattern, recursive=True))

    mapped_files = []
    for f in filtered_files:
        # 得到筛选目录的相对路径
        rel_path = os.path.relpath(f, filtered_dir)
        # 仓库中的路径
        repo_path = os.path.join(repo_dir, rel_path)
        if os.path.exists(repo_path):
            mapped_files.append((f, rel_path.replace("\\", "/")))  # Git命令用 / 分隔
        else:
            print(f"⚠️ 警告: {rel_path} 在Git仓库中不存在，跳过")

    return mapped_files


def extract_git_modifications():
    """从Git仓库提取每个Bug相关文件的修改次数"""
    print("=== 从Git仓库提取文件修改次数 ===")

    organized_data = pd.read_csv(BUG_DATA_FILE)
    print(f"Git仓库: {GIT_REPO}")
    print(f"Bug记录数: {len(organized_data)}")

    if not os.path.exists(GIT_REPO):
        print(f"错误: Git仓库不存在 - {GIT_REPO}")
        return

    original_dir = os.getcwd()
    os.chdir(GIT_REPO)

    try:
        # 验证仓库有效
        result = subprocess.run(['git', 'status'], capture_output=True, text=True)
        if result.returncode != 0:
            print("错误: 不是有效的Git仓库")
            return
        print("Git仓库验证成功")

        # 获取筛选后的文件清单
        mapped_files = get_filtered_source_files(GIT_REPO, FILTERED_DIR)
        print(f"筛选文件数: {len(mapped_files)}")

        all_modifications = {}

        for i, row in organized_data.iterrows():
            bug_id = str(row['issue_id'])
            commit_id = str(row['commit_id'])
            files_str = str(row['files'])

            print(f"处理Bug {bug_id} (Commit: {commit_id})...")

            modifications = get_all_source_files_modifications(commit_id, mapped_files)

            all_modifications[bug_id] = {
                'commit_id': commit_id,
                'modifications': modifications,
                'true_files': parse_files(files_str)
            }

            modified_count = sum(1 for count in modifications.values() if count > 0)
            print(f"  找到 {modified_count}/{len(modifications)} 个文件有修改记录")

        # 保存结果
        with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
            json.dump(all_modifications, f, indent=2, ensure_ascii=False)

        print(f"\n=== 提取完成 ===")
        print(f"成功提取 {len(all_modifications)} 个bug的修改数据")
        print(f"保存到: {OUTPUT_JSON}")

        return all_modifications

    finally:
        os.chdir(original_dir)


def get_all_source_files_modifications(commit_id, mapped_files):
    """获取筛选文件在Git仓库里的修改次数"""
    all_modifications = {}

    for _, rel_path in mapped_files:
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

    return all_modifications


def parse_files(files_str):
    """解析文件字符串"""
    if pd.isna(files_str) or files_str == 'nan':
        return []
    files = []
    for part in str(files_str).split(';'):
        files.extend(part.split(','))
    return [f.strip().replace("\\", "/") for f in files if f.strip()]


def is_matching_file(file_path, true_files):
    """判断文件是否匹配真实错误文件"""
    if not true_files:
        return False

    file_path = file_path.replace("\\", "/")
    for true_file in true_files:
        true_file = true_file.replace("\\", "/")
        if (file_path == true_file or
            file_path.endswith(true_file) or
            true_file in file_path or
            os.path.basename(file_path) == os.path.basename(true_file)):
            return True
    return False


def build_file_pairs_with_modifications():
    """构建包含修改次数的文件对数据集"""
    print("\n=== 构建文件对数据集 ===")

    if not os.path.exists(OUTPUT_JSON):
        print("错误: 未找到Git修改数据文件")
        return

    with open(OUTPUT_JSON, 'r', encoding='utf-8') as f:
        git_modifications = json.load(f)

    organized_data = pd.read_csv(BUG_DATA_FILE)

    # 获取筛选后的文件清单
    mapped_files = get_filtered_source_files(GIT_REPO, FILTERED_DIR)
    print(f"源代码文件数(筛选后): {len(mapped_files)}")

    file_pairs = []

    for _, bug_row in organized_data.iterrows():
        bug_id = str(bug_row['issue_id'])
        commit_id = str(bug_row['commit_id'])
        bug_data = git_modifications.get(bug_id, {})
        modifications = bug_data.get('modifications', {})
        true_files = bug_data.get('true_files', [])

        # 为每个筛选文件创建配对
        for _, rel_path in mapped_files:
            is_true_file = is_matching_file(rel_path, true_files)
            modification_count = modifications.get(rel_path, 0)

            file_pair = {
                'bug_id': bug_id,
                'file_name': rel_path,
                'is_true_file': is_true_file,
                'modification_count': modification_count,
                'commit_id': commit_id
            }
            file_pairs.append(file_pair)

    df = pd.DataFrame(file_pairs)
    df.to_csv(OUTPUT_CSV, index=False, encoding='utf-8-sig')

    print(f"\n=== 文件对数据集构建完成 ===")
    print(f"总文件对数: {len(df)}")
    print(f"Bug数量: {df['bug_id'].nunique()}")
    print(f"文件数量: {df['file_name'].nunique()}")
    print(f"正样本数: {df['is_true_file'].sum()}")
    print(f"负样本数: {(~df['is_true_file']).sum()}")
    print(f"有修改次数的文件对数: {(df['modification_count'] > 0).sum()}")
    print(f"输出文件: {OUTPUT_CSV}")

    return df


# ========== 主程序入口 ==========
if __name__ == "__main__":
    git_data = extract_git_modifications()
    if git_data:
        build_file_pairs_with_modifications()
