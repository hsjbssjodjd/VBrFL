'''
import os
import pandas as pd
import numpy as np
from typing import List
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from git import Repo, GitCommandError
from tqdm import tqdm
from datetime import datetime

# --- 配置参数 ---
# Bug 报告 CSV 文件的路径列表
DATASET_PATHS = {
    'train': r"/media/oscar6/bigdisk/wkb/code/data/iverilog_train.csv",
    'val': r"/media/oscar6/bigdisk/wkb/code/data/iverilog_val.csv",
    'test': r"/media/oscar6/bigdisk/wkb/code/data/iverilog_test.csv",
}

# Iverilog Git 仓库的本地路径
GIT_REPO_PATH = r"/media/oscar6/bigdisk/wkb/FaultLocSim/project/iverilog"

# BGE-M3 模型在本地的路径
EMBEDDING_MODEL_PATH = r"/media/oscar6/bigdisk/wkb/code/bge-m3"

# 输出结果的目录
OUTPUT_DIR = r"llm_ranking_results"

# 缓存向量的目录
EMBEDDINGS_CACHE_DIR = r"code_embeddings_bge_m3_cache"


# --- 全局变量和初始化 ---
try:
    repo = Repo(GIT_REPO_PATH)
except GitCommandError as e:
    print(f"Error: Git repository not found or invalid at {GIT_REPO_PATH}. Please check the path.")
    exit()

try:
    model = SentenceTransformer(EMBEDDING_MODEL_PATH)
except OSError as e:
    print(f"Error: SentenceTransformer model not found at {EMBEDDING_MODEL_PATH}.")
    print("Please ensure the model path is correct and the model is fully downloaded.")
    exit()

# Git 仓库已初始化，用于文件操作
os.makedirs(EMBEDDINGS_CACHE_DIR, exist_ok=True)

def _get_cache_filename(commit_id: str, file_path: str) -> str:
    """为每个文件生成一个唯一的缓存文件名。"""
    # 将文件路径中的非法字符替换为安全字符
    safe_file_path = file_path.replace(os.path.sep, '_').replace(':', '_').replace('?', '_').replace('*', '_')
    return f"{commit_id}_{safe_file_path}.npz"

def get_file_content_at_commit(commit_id: str, file_path: str, repo_path: str) -> str:
    """Gets the content of a specific file at a given commit ID."""
    try:
        import subprocess
        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_path)
        if result.returncode == 0:
            return result.stdout
        return ""
    except Exception:
        return ""

def embed_text(texts: List[str]) -> np.ndarray:
    """Encodes a list of texts into vectors."""
    if not texts:
        return np.zeros((0, model.get_sentence_embedding_dimension()), dtype=np.float32)
    return model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)

def get_code_files_at_commit(commit_id: str, repo_path: str, file_extensions: tuple) -> List[str]:
    """Dynamically finds all files with specified extensions at a specific commit."""
    try:
        import subprocess
        
        # 首先检查 commit 是否存在
        try:
            result = subprocess.run(["git", "show", commit_id, "--name-only", "--format="], 
                                  capture_output=True, text=True, cwd=repo_path)
            if result.returncode != 0:
                print(f"  ⚠️  Commit {commit_id} 不存在，跳过")
                return []
        except Exception as e:
            print(f"  ❌ 检查 commit 时出错: {e}")
            return []
        
        # 获取所有文件列表
        result = subprocess.run(["git", "ls-tree", "-r", "--name-only", commit_id], 
                              capture_output=True, text=True, cwd=repo_path)
        if result.returncode != 0:
            print(f"  ❌ 获取文件列表失败: {result.stderr}")
            return []
        
        files_at_commit = result.stdout.strip().splitlines()
        
        # Filter the files by extension
        filtered_files = [
            f for f in files_at_commit
            if f.endswith(file_extensions)
        ]
        
        if not filtered_files:
            print(f"  ⚠️  Commit {commit_id} 存在但没有 C/C++ 文件")
        
        return filtered_files
    except Exception as e:
        print(f"  ❌ 获取文件列表时出错: {e}")
        return []

def process_and_rank_bugs(csv_path: str, split_name: str):
    """Processes a single bug report dataset and saves global ranking results."""
    print(f"\nStep 1: Loading '{split_name}' dataset from {csv_path}...")
    if not os.path.exists(csv_path):
        print(f"Error: CSV file not found at {csv_path}. Skipping.")
        return
    
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error reading CSV file: {e}. Skipping.")
        return

    all_ranking_results = []
    valid_bugs = 0
    skipped_bugs = 0
    
    print(f"Step 2: Processing each bug report and ranking ALL files for '{split_name}'...")
    
    for _, row in tqdm(df.iterrows(), total=len(df), desc=f"Processing {split_name} Bugs"):
        issue_id = row['issue_id']
        commit_id = row['commit_id']
        message = row['message']
        true_bug_files_str = row['files'] # 真正的出错文件，用于后续评估
        
        bug_emb = embed_text([message])
        
        if bug_emb.size == 0:
            continue

        ranking_data = [] # 存储当前bug的排名数据
        
        # 动态获取当前 commit 下的所有 C/C++ 文件
        all_code_files_at_commit = get_code_files_at_commit(commit_id, GIT_REPO_PATH, ('.c', '.cc', '.cpp'))
        
        # 如果该 commit 下没有找到任何文件，则跳过
        if not all_code_files_at_commit:
             print(f"  ⚠️  Bug {issue_id} 在 commit {commit_id} 下没有找到 C/C++ 文件，跳过")
             skipped_bugs += 1
             continue

        for file_name in all_code_files_at_commit:
            # 检查缓存
            cache_path = os.path.join(EMBEDDINGS_CACHE_DIR, _get_cache_filename(commit_id, file_name))
            
            file_emb = None
            if os.path.exists(cache_path):
                try:
                    file_emb = np.load(cache_path)['arr_0']
                except Exception as e:
                    print(f"  ⚠️  加载缓存文件 {cache_path} 失败: {e}。将重新计算。")
                    file_emb = None
            
            if file_emb is None:
                content = get_file_content_at_commit(commit_id, file_name, GIT_REPO_PATH)
                if content:
                    file_emb = embed_text([content])
                    # 保存到缓存
                    np.savez_compressed(cache_path, file_emb)
            
            if file_emb is not None and file_emb.size > 0:
                similarity = cosine_similarity(bug_emb, file_emb)[0][0]
                ranking_data.append({
                    'issue_id': issue_id,
                    'commit_id': commit_id,
                    'file_name': file_name,
                    'similarity': similarity,
                    'is_true_bug_file': file_name in true_bug_files_str
                })
        
        if not ranking_data:
            print(f"  ⚠️  Bug {issue_id} 无法获取任何文件内容，跳过")
            skipped_bugs += 1
            continue
        
        # 将结果转换为 DataFrame
        ranking_df = pd.DataFrame(ranking_data)
        
        ranking_df = ranking_df.sort_values(by='similarity', ascending=False).reset_index(drop=True)
        ranking_df['rank'] = ranking_df.index + 1
        
        all_ranking_results.append(ranking_df)
        valid_bugs += 1

    print(f"Step 3: Merging and saving results for '{split_name}'...")
    print(f"  📊 处理统计: 有效 {valid_bugs} 个, 跳过 {skipped_bugs} 个, 总计 {len(df)} 个")
    
    if all_ranking_results:
        final_df = pd.concat(all_ranking_results, ignore_index=True)
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        output_path = os.path.join(OUTPUT_DIR, f"bug_ranking_results_global_{split_name}.csv")
        final_df.to_csv(output_path, index=False, encoding='utf-8')
        print(f"Successfully saved all ranking results to {output_path}")
        print(f"  📁 输出文件包含 {len(final_df)} 行数据")
    else:
        print(f"No valid bug data found for '{split_name}' to process.")

def main():
    """Main function to orchestrate processing of all datasets."""
    start_time = datetime.now()
    
    for split_name, csv_path in DATASET_PATHS.items():
        process_and_rank_bugs(csv_path, split_name)

    end_time = datetime.now()
    print(f"\nTotal execution time: {end_time - start_time}")

if __name__ == "__main__":
    main()

#对Verilator进行提取大模型特征
import os
import pandas as pd
import numpy as np
from typing import List, Optional
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from git import Repo, GitCommandError
from tqdm import tqdm
from datetime import datetime
import subprocess

# （省略原有全局变量定义，和之前一致）
DATASET_PATHS = {
    'train': r"/media/oscar6/6F682A90B86D8F9F2/wkb/code/data_Verilator/Verilator_train.csv",
    'val': r"/media/oscar6/6F682A90B86D8F9F2/wkb/code/data_Verilator/Verilator_val.csv",
    'test': r"/media/oscar6/6F682A90B86D8F9F2/wkb/code/data_Verilator/Verilator_test.csv",
}
GIT_REPO_PATH = r"/media/oscar6/6F682A90B86D8F9F2/wkb/FaultLocSim/project/verilator"
EMBEDDING_MODEL_PATH = r"/media/oscar6/6F682A90B86D8F9F2/wkb/code/bge-m3"
OUTPUT_DIR = r"data_Verilator/llm_ranking_results"
EMBEDDINGS_CACHE_DIR = r"data_Verilator/code_embeddings_bge_m3_cache"
# 新增：断点续跑记录文件路径
CHECKPOINT_DIR = r"data_Verilator/checkpoints"
# 新增：每处理N个bug保存一次结果（避免内存累积）
BATCH_SAVE_SIZE = 50
# --- 全局变量和初始化 ---
try:
    repo = Repo(GIT_REPO_PATH)
except GitCommandError as e:
    print(f"Error: Git repository not found or invalid at {GIT_REPO_PATH}. Please check the path.")
    exit()

try:
    model = SentenceTransformer(EMBEDDING_MODEL_PATH)
except OSError as e:
    print(f"Error: SentenceTransformer model not found at {EMBEDDING_MODEL_PATH}.")
    print("Please ensure the model path is correct and the model is fully downloaded.")
    exit()

os.makedirs(EMBEDDINGS_CACHE_DIR, exist_ok=True)

def get_checkpoint_path(split_name: str) -> str:
    """获取断点记录文件路径"""
    return os.path.join(CHECKPOINT_DIR, f"{split_name}_checkpoint.json")

def load_checkpoint(split_name: str) -> set:
    """加载已处理的bug ID集合"""
    checkpoint_path = get_checkpoint_path(split_name)
    if os.path.exists(checkpoint_path):
        try:
            with open(checkpoint_path, 'r', encoding='utf-8') as f:
                return set(json.load(f))
        except Exception as e:
            print(f"⚠️ 加载断点失败: {e}，将重新开始处理")
            return set()
    return set()

def save_checkpoint(split_name: str, processed_issues: set):
    """保存已处理的bug ID到断点文件"""
    checkpoint_path = get_checkpoint_path(split_name)
    try:
        with open(checkpoint_path, 'w', encoding='utf-8') as f:
            json.dump(list(processed_issues), f)
    except Exception as e:
        print(f"⚠️ 保存断点失败: {e}")

def clean_old_cache(keep_commit: str = None):
    """清理除当前commit外的旧缓存（减少磁盘/内存占用）"""
    if not CLEAN_OLD_CACHE:
        return
    try:
        for cache_file in os.listdir(EMBEDDINGS_CACHE_DIR):
            if keep_commit and cache_file.startswith(keep_commit[:8]):
                continue  # 保留当前commit的缓存
            file_path = os.path.join(EMBEDDINGS_CACHE_DIR, cache_file)
            os.remove(file_path)
        # 强制垃圾回收
        gc.collect()
        print(f"✅ 清理旧缓存完成（保留 {keep_commit[:8]} 相关缓存）")
    except Exception as e:
        print(f"⚠️ 清理缓存失败: {e}")
        
def get_original_head(repo_path: str) -> Optional[str]:
    """获取仓库当前的原始 HEAD（分支名/commit），用于后续恢复"""
    try:
        # 获取当前分支名（如果在分支上）
        cmd_branch = ["git", "rev-parse", "--abbrev-ref", "HEAD"]
        result_branch = subprocess.run(cmd_branch, capture_output=True, text=True, cwd=repo_path)
        if result_branch.returncode == 0 and result_branch.stdout.strip() != "HEAD":
            return result_branch.stdout.strip()  # 返回分支名
        else:
            # 如果是游离头指针，返回当前 commit hash
            cmd_commit = ["git", "rev-parse", "HEAD"]
            result_commit = subprocess.run(cmd_commit, capture_output=True, text=True, cwd=repo_path)
            if result_commit.returncode == 0:
                return result_commit.stdout.strip()
        return None
    except Exception as e:
        print(f"  ❌ 获取原始 HEAD 失败: {str(e)}")
        return None

def force_checkout_commit(commit_id: str, repo_path: str) -> tuple[bool, Optional[str]]:
    """
    强制切到目标 commit（临时），并记录原始 HEAD 用于恢复
    :param commit_id: 目标 commit ID
    :param repo_path: Git 仓库路径
    :return: (是否切换成功, 原始 HEAD 标识)
    """
    # 第一步：记录原始 HEAD
    original_head = get_original_head(repo_path)
    if not original_head:
        print(f"  ❌ 无法获取原始 HEAD，跳过切换 commit {commit_id}")
        return False, None
    
    try:
        # 第二步：强制切到目标 commit（游离头指针）
        # 先重置当前修改（不影响原始分支，只影响工作区）
        cmd_reset = ["git", "reset", "--hard", "HEAD"]
        subprocess.run(cmd_reset, capture_output=True, text=True, cwd=repo_path)
        
        # 清除未跟踪文件（仅在当前游离状态生效）
        cmd_clean = ["git", "clean", "-fdx"]  # 删除未跟踪文件/目录
        subprocess.run(cmd_clean, capture_output=True, text=True, cwd=repo_path)
        
        # 强制切到目标 commit
        cmd_checkout = ["git", "checkout", "-f", commit_id]
        result_checkout = subprocess.run(cmd_checkout, capture_output=True, text=True, cwd=repo_path)
        
        if result_checkout.returncode == 0:
            print(f"  ✅ 临时切换到 commit: {commit_id[:8]} (原始 HEAD: {original_head})")
            return True, original_head
        else:
            print(f"  ❌ 切换 commit {commit_id} 失败: {result_checkout.stderr}")
            return False, original_head
    except Exception as e:
        print(f"  ❌ 切换 commit 异常: {str(e)}")
        return False, original_head

def restore_original_head(original_head: str, repo_path: str) -> bool:
    """
    恢复仓库到原始 HEAD 状态
    :param original_head: 原始 HEAD（分支名/commit）
    :param repo_path: Git 仓库路径
    :return: 是否恢复成功
    """
    try:
        # 强制切回原始 HEAD
        cmd_checkout = ["git", "checkout", "-f", original_head]
        result = subprocess.run(cmd_checkout, capture_output=True, text=True, cwd=repo_path)
        if result.returncode == 0:
            print(f"  ✅ 恢复到原始 HEAD: {original_head}")
            return True
        else:
            print(f"  ❌ 恢复原始 HEAD 失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"  ❌ 恢复 HEAD 异常: {str(e)}")
        return False

def _get_cache_filename(commit_id: str, file_path: str) -> str:
    """为每个文件生成唯一缓存文件名"""
    safe_file_path = file_path.replace(os.path.sep, '_').replace(':', '_').replace('?', '_').replace('*', '_')
    return f"{commit_id}_{safe_file_path}.npz"

def get_file_content_at_commit(commit_id: str, file_path: str, repo_path: str) -> str:
    """获取目标 commit 下指定文件的内容（无需切换分支，直接通过 git show 获取）"""
    try:
        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_path)
        if result.returncode == 0:
            return result.stdout
        return ""
    except Exception:
        return ""

def embed_text(texts: List[str]) -> np.ndarray:
    """文本向量化"""
    if not texts:
        return np.zeros((0, model.get_sentence_embedding_dimension()), dtype=np.float32)
    emb = model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
    gc.collect()
    return emb

def get_code_files_at_commit(commit_id: str, repo_path: str, file_extensions: tuple) -> tuple[List[str], Optional[str]]:
    """
    获取目标 commit 下的指定后缀文件（临时切换+恢复）
    :return: (文件列表, 原始 HEAD 标识)
    """
    # 第一步：强制切换到目标 commit
    switch_success, original_head = force_checkout_commit(commit_id, repo_path)
    if not switch_success:
        return [], original_head
    
    try:
        # 第二步：获取文件列表
        result = subprocess.run(["git", "ls-tree", "-r", "--name-only", commit_id], 
                              capture_output=True, text=True, cwd=repo_path)
        if result.returncode != 0:
            print(f"  ❌ 获取文件列表失败: {result.stderr}")
            return [], original_head
        
        files_at_commit = result.stdout.strip().splitlines()
        filtered_files = [f for f in files_at_commit if f.endswith(file_extensions)]
        
        if not filtered_files:
            print(f"  ⚠️  Commit {commit_id} 无 C/C++ 文件")
        
        return filtered_files, original_head
    except Exception as e:
        print(f"  ❌ 获取文件列表异常: {e}")
        return [], original_head

def process_and_rank_bugs(csv_path: str, split_name: str):
    """处理单个数据集，核心逻辑增加 HEAD 恢复"""
    print(f"\nStep 1: Loading '{split_name}' dataset from {csv_path}...")
    if not os.path.exists(csv_path):
        print(f"Error: CSV file not found at {csv_path}. Skipping.")
        return
    
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error reading CSV file: {e}. Skipping.")
        return

    all_ranking_results = []
    valid_bugs = 0
    skipped_bugs = 0
    
    print(f"Step 2: Processing each bug report and ranking ALL files for '{split_name}'...")
    
    for _, row in tqdm(df.iterrows(), total=len(df), desc=f"Processing {split_name} Bugs"):
        issue_id = row['issue_id']
        commit_id = row['commit_id']
        message = row['message']
        true_bug_files_str = row['files']
        
        bug_emb = embed_text([message])
        if bug_emb.size == 0:
            continue

        ranking_data = []
        # 1. 获取目标 commit 的文件列表（临时切换）
        all_code_files_at_commit, original_head = get_code_files_at_commit(
            commit_id, GIT_REPO_PATH, ('.c', '.cc', '.cpp')
        )
        
        # 2. 无论是否获取到文件，都先恢复原始 HEAD
        if original_head:
            restore_original_head(original_head, GIT_REPO_PATH)
        
        # 3. 检查文件列表是否有效
        if not all_code_files_at_commit:
             print(f"  ⚠️  Bug {issue_id} 在 commit {commit_id} 下无有效文件，跳过")
             skipped_bugs += 1
             continue

        # 4. 处理文件内容（无需切换分支，直接用 git show 获取）
        for file_name in all_code_files_at_commit:
            cache_path = os.path.join(EMBEDDINGS_CACHE_DIR, _get_cache_filename(commit_id, file_name))
            
            file_emb = None
            if os.path.exists(cache_path):
                try:
                    file_emb = np.load(cache_path)['arr_0']
                except Exception as e:
                    print(f"  ⚠️  加载缓存失败 {cache_path}: {e}，重新计算")
                    file_emb = None
            
            if file_emb is None:
                # 关键：用 git show 直接获取目标 commit 的文件内容，无需切换分支
                content = get_file_content_at_commit(commit_id, file_name, GIT_REPO_PATH)
                if content:
                    file_emb = embed_text([content])
                    np.savez_compressed(cache_path, file_emb)
            
            if file_emb is not None and file_emb.size > 0:
                similarity = cosine_similarity(bug_emb, file_emb)[0][0]
                ranking_data.append({
                    'issue_id': issue_id,
                    'commit_id': commit_id,
                    'file_name': file_name,
                    'similarity': similarity,
                    'is_true_bug_file': file_name in true_bug_files_str
                })
        
        if not ranking_data:
            print(f"  ⚠️  Bug {issue_id} 无有效文件内容，跳过")
            skipped_bugs += 1
            continue
        
        # 生成排名结果
        ranking_df = pd.DataFrame(ranking_data)
        ranking_df = ranking_df.sort_values(by='similarity', ascending=False).reset_index(drop=True)
        ranking_df['rank'] = ranking_df.index + 1
        
        all_ranking_results.append(ranking_df)
        valid_bugs += 1

    # 保存结果
    print(f"Step 3: Merging and saving results for '{split_name}'...")
    print(f"  📊 统计: 有效 {valid_bugs} 个, 跳过 {skipped_bugs} 个, 总计 {len(df)} 个")
    
    if all_ranking_results:
        final_df = pd.concat(all_ranking_results, ignore_index=True)
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        output_path = os.path.join(OUTPUT_DIR, f"bug_ranking_results_global_{split_name}.csv")
        final_df.to_csv(output_path, index=False, encoding='utf-8')
        print(f"✅ 保存结果到 {output_path} (共 {len(final_df)} 行)")
    else:
        print(f"❌ {split_name} 无有效数据")

def main():
    """主函数"""
    start_time = datetime.now()
    for split_name, csv_path in DATASET_PATHS.items():
        process_and_rank_bugs(csv_path, split_name)
    end_time = datetime.now()
    print(f"\n总执行时间: {end_time - start_time}")

if __name__ == "__main__":
    main()
'''
import os
import gc
import pandas as pd
import numpy as np
from typing import List, Optional, Dict
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from git import Repo, GitCommandError
from tqdm import tqdm
from datetime import datetime
import subprocess
import json

# （省略原有全局变量定义，和之前一致）
DATASET_PATHS = {
    'train': r"/media/oscar6/6F682A90B86D8F9F2/wkb/code/data_Verilator/Verilator_train.csv",
    'val': r"/media/oscar6/6F682A90B86D8F9F2/wkb/code/data_Verilator/Verilator_val.csv",
    'test': r"/media/oscar6/6F682A90B86D8F9F2/wkb/code/data_Verilator/Verilator_test.csv",
}
GIT_REPO_PATH = r"/media/oscar6/6F682A90B86D8F9F2/wkb/FaultLocSim/project/verilator"
EMBEDDING_MODEL_PATH = r"/media/oscar6/6F682A90B86D8F9F2/wkb/code/bge-m3"
OUTPUT_DIR = r"data_Verilator/llm_ranking_results"
EMBEDDINGS_CACHE_DIR = r"data_Verilator/code_embeddings_bge_m3_cache"
# 新增：断点续跑记录文件路径
CHECKPOINT_DIR = r"data_Verilator/checkpoints"
# 新增：每处理N个bug保存一次结果（避免内存累积）
BATCH_SAVE_SIZE = 50
# 新增：是否清理旧缓存（可选，建议设为False，缓存能复用；内存不够则设为True）
CLEAN_OLD_CACHE = False

# --- 全局变量和初始化 ---
try:
    repo = Repo(GIT_REPO_PATH)
except GitCommandError as e:
    print(f"Error: Git repository not found or invalid at {GIT_REPO_PATH}. Please check the path.")
    exit()

try:
    model = SentenceTransformer(EMBEDDING_MODEL_PATH)

except OSError as e:
    print(f"Error: SentenceTransformer model not found at {EMBEDDING_MODEL_PATH}.")
    print("Please ensure the model path is correct and the model is fully downloaded.")
    exit()

# 创建必要目录
os.makedirs(EMBEDDINGS_CACHE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(CHECKPOINT_DIR, exist_ok=True)

# ---------------------- 新增：断点续跑相关函数 ----------------------
def get_checkpoint_path(split_name: str) -> str:
    """获取断点记录文件路径"""
    return os.path.join(CHECKPOINT_DIR, f"{split_name}_checkpoint.json")

def load_checkpoint(split_name: str) -> set:
    """加载已处理的bug ID集合"""
    checkpoint_path = get_checkpoint_path(split_name)
    if os.path.exists(checkpoint_path):
        try:
            with open(checkpoint_path, 'r', encoding='utf-8') as f:
                return set(json.load(f))
        except Exception as e:
            print(f"⚠️ 加载断点失败: {e}，将重新开始处理")
            return set()
    return set()

def save_checkpoint(split_name: str, processed_issues: set):
    """保存已处理的bug ID到断点文件"""
    checkpoint_path = get_checkpoint_path(split_name)
    try:
        with open(checkpoint_path, 'w', encoding='utf-8') as f:
            json.dump(list(processed_issues), f)
    except Exception as e:
        print(f"⚠️ 保存断点失败: {e}")

def clean_old_cache(keep_commit: str = None):
    """清理除当前commit外的旧缓存（减少磁盘/内存占用）"""
    if not CLEAN_OLD_CACHE:
        return
    try:
        for cache_file in os.listdir(EMBEDDINGS_CACHE_DIR):
            if keep_commit and cache_file.startswith(keep_commit[:8]):
                continue  # 保留当前commit的缓存
            file_path = os.path.join(EMBEDDINGS_CACHE_DIR, cache_file)
            os.remove(file_path)
        # 强制垃圾回收
        gc.collect()
        print(f"✅ 清理旧缓存完成（保留 {keep_commit[:8]} 相关缓存）")
    except Exception as e:
        print(f"⚠️ 清理缓存失败: {e}")

# ---------------------- 原有函数优化 ----------------------
def get_original_head(repo_path: str) -> Optional[str]:
    """获取仓库当前的原始 HEAD（分支名/commit），用于后续恢复"""
    try:
        cmd_branch = ["git", "rev-parse", "--abbrev-ref", "HEAD"]
        result_branch = subprocess.run(cmd_branch, capture_output=True, text=True, cwd=repo_path)
        if result_branch.returncode == 0 and result_branch.stdout.strip() != "HEAD":
            return result_branch.stdout.strip()
        else:
            cmd_commit = ["git", "rev-parse", "HEAD"]
            result_commit = subprocess.run(cmd_commit, capture_output=True, text=True, cwd=repo_path)
            if result_commit.returncode == 0:
                return result_commit.stdout.strip()
        return None
    except Exception as e:
        print(f"  ❌ 获取原始 HEAD 失败: {str(e)}")
        return None

def force_checkout_commit(commit_id: str, repo_path: str) -> tuple[bool, Optional[str]]:
    """强制切到目标 commit（临时），并记录原始 HEAD 用于恢复"""
    original_head = get_original_head(repo_path)
    if not original_head:
        print(f"  ❌ 无法获取原始 HEAD，跳过切换 commit {commit_id}")
        return False, None
    
    try:
        cmd_reset = ["git", "reset", "--hard", "HEAD"]
        subprocess.run(cmd_reset, capture_output=True, text=True, cwd=repo_path)
        
        cmd_clean = ["git", "clean", "-fdx"]
        subprocess.run(cmd_clean, capture_output=True, text=True, cwd=repo_path)
        
        cmd_checkout = ["git", "checkout", "-f", commit_id]
        result_checkout = subprocess.run(cmd_checkout, capture_output=True, text=True, cwd=repo_path)
        
        if result_checkout.returncode == 0:
            print(f"  ✅ 临时切换到 commit: {commit_id[:8]} (原始 HEAD: {original_head})")
            return True, original_head
        else:
            print(f"  ❌ 切换 commit {commit_id} 失败: {result_checkout.stderr}")
            return False, original_head
    except Exception as e:
        print(f"  ❌ 切换 commit 异常: {str(e)}")
        return False, original_head

def restore_original_head(original_head: str, repo_path: str) -> bool:
    """恢复仓库到原始 HEAD 状态"""
    try:
        cmd_checkout = ["git", "checkout", "-f", original_head]
        result = subprocess.run(cmd_checkout, capture_output=True, text=True, cwd=repo_path)
        if result.returncode == 0:
            print(f"  ✅ 恢复到原始 HEAD: {original_head}")
            return True
        else:
            print(f"  ❌ 恢复原始 HEAD 失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"  ❌ 恢复 HEAD 异常: {str(e)}")
        return False

def _get_cache_filename(commit_id: str, file_path: str) -> str:
    """为每个文件生成唯一缓存文件名"""
    safe_file_path = file_path.replace(os.path.sep, '_').replace(':', '_').replace('?', '_').replace('*', '_')
    return f"{commit_id}_{safe_file_path}.npz"

def get_file_content_at_commit(commit_id: str, file_path: str, repo_path: str) -> str:
    """获取目标 commit 下指定文件的内容"""
    try:
        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_path)
        if result.returncode == 0:
            return result.stdout
        return ""
    except Exception:
        return ""

def embed_text(texts: List[str]) -> np.ndarray:
    """文本向量化（优化：降低内存占用）"""
    if not texts:
        return np.zeros((0, model.get_sentence_embedding_dimension()), dtype=np.float32)
    # 优化：分批编码 + 释放中间内存
    emb = model.encode(
        texts, 
        normalize_embeddings=True, 
        convert_to_numpy=True
    )
    # 强制释放模型临时内存
    gc.collect()
    return emb

def get_code_files_at_commit(commit_id: str, repo_path: str, file_extensions: tuple) -> tuple[List[str], Optional[str]]:
    """获取目标 commit 下的指定后缀文件"""
    switch_success, original_head = force_checkout_commit(commit_id, repo_path)
    if not switch_success:
        return [], original_head
    
    try:
        result = subprocess.run(["git", "ls-tree", "-r", "--name-only", commit_id], 
                              capture_output=True, text=True, cwd=repo_path)
        if result.returncode != 0:
            print(f"  ❌ 获取文件列表失败: {result.stderr}")
            return [], original_head
        
        files_at_commit = result.stdout.strip().splitlines()
        filtered_files = [f for f in files_at_commit if f.endswith(file_extensions)]
        
        if not filtered_files:
            print(f"  ⚠️  Commit {commit_id} 无 C/C++ 文件")
        
        return filtered_files, original_head
    except Exception as e:
        print(f"  ❌ 获取文件列表异常: {e}")
        return [], original_head

# ---------------------- 核心函数：断点续跑 + 内存优化 ----------------------
def process_and_rank_bugs(csv_path: str, split_name: str):
    """处理单个数据集（支持断点续跑 + 内存优化）"""
    print(f"\nStep 1: Loading '{split_name}' dataset from {csv_path}...")
    if not os.path.exists(csv_path):
        print(f"Error: CSV file not found at {csv_path}. Skipping.")
        return
    
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error reading CSV file: {e}. Skipping.")
        return

    # 加载断点：获取已处理的bug ID
    processed_issues = load_checkpoint(split_name)
    print(f"✅ 已处理 {len(processed_issues)} 个bug，将从剩余部分开始")
    
    # 过滤未处理的bug
    df_unprocessed = df[~df['issue_id'].isin(processed_issues)].reset_index(drop=True)
    if len(df_unprocessed) == 0:
        print(f"✅ {split_name} 数据集已全部处理完成！")
        return

    # 初始化批次结果存储
    batch_results = []
    valid_bugs = 0
    skipped_bugs = 0
    total_processed_in_batch = 0
    
    print(f"Step 2: Processing unprocessed bug reports for '{split_name}'...")
    
    for _, row in tqdm(df_unprocessed.iterrows(), total=len(df_unprocessed), desc=f"Processing {split_name} Bugs"):
        issue_id = row['issue_id']
        commit_id = row['commit_id']
        message = row['message']
        true_bug_files_str = row['files']
        
        # 跳过空消息
        if pd.isna(message) or message.strip() == "":
            skipped_bugs += 1
            processed_issues.add(issue_id)
            save_checkpoint(split_name, processed_issues)
            continue
        
        # 生成bug向量（优化：生成后立即释放临时变量）
        bug_emb = embed_text([message])
        if bug_emb.size == 0:
            skipped_bugs += 1
            processed_issues.add(issue_id)
            save_checkpoint(split_name, processed_issues)
            continue

        ranking_data = []
        # 1. 获取文件列表
        all_code_files_at_commit, original_head = get_code_files_at_commit(
            commit_id, GIT_REPO_PATH, ('.c', '.cc', '.cpp')
        )
        
        # 2. 恢复原始HEAD
        if original_head:
            restore_original_head(original_head, GIT_REPO_PATH)
        
        # 3. 检查文件列表
        if not all_code_files_at_commit:
            print(f"  ⚠️  Bug {issue_id} 在 commit {commit_id} 下无有效文件，跳过")
            skipped_bugs += 1
            processed_issues.add(issue_id)
            save_checkpoint(split_name, processed_issues)
            # 清理当前commit缓存（可选）
            clean_old_cache(commit_id)
            gc.collect()
            continue

        # 4. 处理文件内容
        for file_name in all_code_files_at_commit:
            cache_path = os.path.join(EMBEDDINGS_CACHE_DIR, _get_cache_filename(commit_id, file_name))
            
            file_emb = None
            if os.path.exists(cache_path):
                try:
                    file_emb = np.load(cache_path)['arr_0']
                except Exception as e:
                    print(f"  ⚠️  加载缓存失败 {cache_path}: {e}，重新计算")
                    file_emb = None
            
            if file_emb is None:
                content = get_file_content_at_commit(commit_id, file_name, GIT_REPO_PATH)
                if content:
                    file_emb = embed_text([content])
                    np.savez_compressed(cache_path, file_emb)
                # 释放content内存
                del content
                gc.collect()
            
            if file_emb is not None and file_emb.size > 0:
                similarity = cosine_similarity(bug_emb, file_emb)[0][0]
                ranking_data.append({
                    'issue_id': issue_id,
                    'commit_id': commit_id,
                    'file_name': file_name,
                    'similarity': similarity,
                    'is_true_bug_file': file_name in true_bug_files_str
                })
            
            # 释放文件向量内存
            del file_emb
            gc.collect()
        
        # 释放bug向量内存
        del bug_emb
        gc.collect()

        if not ranking_data:
            print(f"  ⚠️  Bug {issue_id} 无有效文件内容，跳过")
            skipped_bugs += 1
            processed_issues.add(issue_id)
            save_checkpoint(split_name, processed_issues)
            # 清理缓存
            clean_old_cache(commit_id)
            gc.collect()
            continue
        
        # 生成排名
        ranking_df = pd.DataFrame(ranking_data)
        ranking_df = ranking_df.sort_values(by='similarity', ascending=False).reset_index(drop=True)
        ranking_df['rank'] = ranking_df.index + 1
        
        # 添加到批次结果
        batch_results.append(ranking_df)
        valid_bugs += 1
        total_processed_in_batch += 1
        processed_issues.add(issue_id)
        
        # 每处理BATCH_SAVE_SIZE个bug，保存一次结果 + 清理内存
        if total_processed_in_batch >= BATCH_SAVE_SIZE:
            # 合并并保存批次结果
            batch_df = pd.concat(batch_results, ignore_index=True)
            output_path = os.path.join(OUTPUT_DIR, f"bug_ranking_results_global_{split_name}_partial.csv")
            # 如果文件已存在，追加；否则新建
            if os.path.exists(output_path):
                existing_df = pd.read_csv(output_path)
                final_batch_df = pd.concat([existing_df, batch_df], ignore_index=True)
            else:
                final_batch_df = batch_df
            final_batch_df.to_csv(output_path, index=False, encoding='utf-8')
            
            # 重置批次结果 + 保存断点 + 清理内存
            batch_results = []
            total_processed_in_batch = 0
            save_checkpoint(split_name, processed_issues)
            clean_old_cache()
            gc.collect()
            print(f"✅ 批次保存完成，已处理 {len(processed_issues)} 个bug")
        
        # 清理当前bug的临时变量
        del ranking_data, ranking_df
        gc.collect()

    # 处理剩余的批次结果
    if batch_results:
        batch_df = pd.concat(batch_results, ignore_index=True)
        output_path = os.path.join(OUTPUT_DIR, f"bug_ranking_results_global_{split_name}_partial.csv")
        if os.path.exists(output_path):
            existing_df = pd.read_csv(output_path)
            final_df = pd.concat([existing_df, batch_df], ignore_index=True)
        else:
            final_df = batch_df
        final_df.to_csv(output_path, index=False, encoding='utf-8')
    
    # 最终合并为完整结果文件
    partial_path = os.path.join(OUTPUT_DIR, f"bug_ranking_results_global_{split_name}_partial.csv")
    final_path = os.path.join(OUTPUT_DIR, f"bug_ranking_results_global_{split_name}.csv")
    if os.path.exists(partial_path):
        final_df = pd.read_csv(partial_path)
        final_df.to_csv(final_path, index=False, encoding='utf-8')
        # 可选：删除临时批次文件
        # os.remove(partial_path)
    
    # 保存最终断点
    save_checkpoint(split_name, processed_issues)
    
    # 输出统计
    print(f"Step 3: Finished processing '{split_name}'...")
    print(f"  📊 统计: 本次有效 {valid_bugs} 个, 本次跳过 {skipped_bugs} 个")
    print(f"  📊 累计: 已处理 {len(processed_issues)} 个, 总计 {len(df)} 个")
    print(f"✅ 最终结果保存到 {final_path}")

def main():
    """主函数"""
    start_time = datetime.now()
    
    for split_name, csv_path in DATASET_PATHS.items():
        process_and_rank_bugs(csv_path, split_name)
        # 处理完一个数据集后，强制垃圾回收
        gc.collect()

    end_time = datetime.now()
    print(f"\nTotal execution time: {end_time - start_time}")

if __name__ == "__main__":
    # 启动时强制垃圾回收
    gc.collect()
    main()