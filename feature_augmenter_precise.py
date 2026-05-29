import os
import json
from typing import List, Tuple, Dict
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import subprocess
from tqdm import tqdm
import warnings

# =================================================================
# 1. 路径和常量配置
# =================================================================

# Git 仓库根目录（用于按 commit 提取代码）
GIT_REPO = r"/media/oscar6/bigdisk/wkb/FaultLocSim/project/iverilog"

# GPT 生成的结构化 Bug 报告根目录 (用于提取 Testcase)
GPT_REPORTS_DIR = r"/media/oscar6/bigdisk/wkb/code/dataset/structured_bug_reports" 

# --- 输入数据: 仅使用 CSV 文件 ---
#TRAIN_IN_CSV = r"data/train_hardneg_1_5_bge.csv"
#VAL_IN_CSV = r"data/val_hardneg_1_5_bge.csv"
#TEST_INCSV = r"data/test_fullrepo_candidates_bge.csv"
TRAIN_IN_CSV = r"data/train_fullrepo_candidates_bge.csv"
VAL_IN_CSV = r"data/val_fullrepo_candidates_bge.csv"

# --- 输出数据: 新文件，包含所有特征：使用 _augmented 后缀 ---
#TRAIN_OUT_CSV = r"dataset/train_hardneg_1_5_bge_augmented.csv"
#VAL_OUT_CSV = r"dataset/val_hardneg_1_5_bge_augmented.csv"
#TEST_OUT_CSV = r"dataset/test_fullrepo_bge_augmented.csv"
TRAIN_OUT_CSV = r"dataset/train_fullrepo_bge_augmented.csv"
VAL_OUT_CSV = r"dataset/va_fullrepo_bge_augmented.csv"
# 模型名称
EMB_MODEL = r"/media/oscar6/bigdisk/wkb/code/bge-m3"

# 分块参数
CHUNK_SIZE = 4000    
CHUNK_OVERLAP = 400  

# =================================================================
# 2. 核心工具函数
# =================================================================

def l2_normalize(vecs: np.ndarray) -> np.ndarray:
    """对向量进行 L2 归一化"""
    norms = np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-12
    return vecs / norms


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """将文本分块，并带重叠"""
    if not text:
        return []
    n = len(text)
    if n <= size:
        return [text]
    chunks = []
    start = 0
    step = max(1, size - overlap)
    while start < n:
        end = min(n, start + size)
        chunks.append(text[start:end])
        if end == n:
            break
        start += step
    return chunks


def embed_texts(model: SentenceTransformer, texts: List[str]) -> np.ndarray:
    """计算文本的嵌入向量，并进行 L2 归一化"""
    if not texts:
        return np.zeros((0, model.get_sentence_embedding_dimension()), dtype=np.float32)
    emb = model.encode(texts, normalize_embeddings=False, batch_size=32, convert_to_numpy=True, show_progress_bar=False)
    return l2_normalize(emb.astype(np.float32))


def compute_chunk_similarity(query_emb: np.ndarray, code_content: str, model: SentenceTransformer) -> Tuple[float, np.ndarray]:
    """
    计算查询向量与代码内容分块的最大相似度，并返回代码分块的均值向量。
    query_emb: (1, D) 已经过 L2 归一化的查询向量。
    返回: (最大分块相似度, 文件均值嵌入向量)
    """
    emb_dim = model.get_sentence_embedding_dimension()
    
    if query_emb.shape[0] == 0:
        return 0.0, np.zeros((emb_dim,), dtype=np.float32)

    chunks = chunk_text(code_content)
    if not chunks:
        return 0.0, np.zeros((emb_dim,), dtype=np.float32)

    code_chunk_embs = embed_texts(model, chunks)  # (K, D)
    
    # 余弦相似度 = 点积
    sims = cosine_similarity(query_emb, code_chunk_embs)[0]  # (K,)
    sim_max = float(np.max(sims))

    # 计算文件级均值向量 (D,)，并 L2 归一化
    file_emb = l2_normalize(np.mean(code_chunk_embs, axis=0, keepdims=True))[0]
    
    return sim_max, file_emb


def _git_show_file(commit_id: str, file_path: str) -> str:
    """使用 git show 提取特定 commit ID 下的文件内容"""
    try:
        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            encoding='utf-8', 
            cwd=GIT_REPO,
            check=False,
            timeout=10 # 设置超时，防止卡死
        )
        
        if result.returncode == 0:
            return result.stdout
        
        # 常见错误：文件不存在于该 commit
        return ""
        
    except Exception as e:
        print(f"Git Error for {commit_id}:{file_path}: {e}")
        return ""

def load_testcase(bug_id: int) -> str:
    """从 GPT 结构化报告中加载 Testcase (Verilog)"""
    bug_id_str = str(bug_id)
    gpt_report_path = os.path.join(GPT_REPORTS_DIR, f"bug_report_{bug_id_str}.formatted.json")
    if os.path.exists(gpt_report_path):
        try:
            with open(gpt_report_path, 'r', encoding='utf-8') as f:
                gpt_data = json.load(f)
            testcase = gpt_data.get("Testcase (Verilog)", "")
            if testcase and testcase.lower().strip() not in ('[]', 'null', ''):
                return testcase
        except Exception:
            pass
    return ""

# =================================================================
# 3. 特征增广核心函数
# =================================================================

def process_split(in_csv: str, out_csv: str, model: SentenceTransformer, split_name: str):
    """
    处理单个数据集：读取 CSV，计算 Testcase 特征，并写入新的 CSV 文件。
    """
    print(f"\n开始处理 {split_name} 数据集，从 CSV 中增广 Testcase 相似度特征...")

    if not os.path.exists(in_csv):
        print(f"⚠️  跳过 {split_name}: 输入文件不存在 {in_csv}")
        return

    # 1. 读取 CSV 文件
    df = pd.read_csv(in_csv)
    print(f"  读取 {len(df)} 行数据.")

    # 2. 预计算 Testcase 嵌入 (按 bug_id 分组，避免重复计算)
    unique_bug_ids = df['bug_id'].unique()
    testcase_cache: Dict[int, np.ndarray] = {}

    print(f"  正在预计算 {len(unique_bug_ids)} 个 Bug 的 Testcase 嵌入...")
    for bug_id in tqdm(unique_bug_ids, desc="Testcase Embedding"):
        testcase_content = load_testcase(bug_id)
        if testcase_content:
            # 使用 Testcase 作为查询
            testcase_emb = embed_texts(model, [testcase_content]) # (1, D)
            testcase_cache[bug_id] = testcase_emb[0] if testcase_emb.shape[0] > 0 else None
        else:
            # 如果 Testcase 为空，则存 None，表示该 Bug 无法计算 Testcase 特征
            testcase_cache[bug_id] = None

    # 3. 初始化新特征列
    df['bge_similarity_max_testcase'] = 0.0
    df['bge_similarity_file_mean_testcase'] = 0.0

    emb_dim = model.get_sentence_embedding_dimension()
    
    # 更改目录以执行 git 命令
    original_dir = os.getcwd()
    os.chdir(GIT_REPO)
    
    try:
        # 4. 遍历所有行，计算并追加特征
        print(f"  正在计算 {split_name} 数据集 Testcase 相似度...")
        for index, row in tqdm(df.iterrows(), total=len(df), desc="Calculating Sim"):
            bug_id = row['bug_id']
            commit_id = row['commit_id']
            file_name = row['file_name'].replace("\\", "/")
            
            testcase_emb_vec = testcase_cache.get(bug_id)
            
            # 如果没有 Testcase 嵌入，则跳过计算，特征保持为 0.0
            if testcase_emb_vec is None:
                continue
                
            # A. 提取源代码内容
            code = _git_show_file(commit_id, file_name)

            if code:
                testcase_query_emb = testcase_emb_vec[np.newaxis, :] # 转换回 (1, D) 形状
                
                # B. 计算 Testcase Max Sim，并获取文件均值向量 (file_emb)
                sim_max_testcase, file_emb = compute_chunk_similarity(testcase_query_emb, code, model)
                
                # C. 文件级均值向量与 Testcase_emb 的相似度 (Testcase Mean Sim)
                sim_file_mean_testcase = 0.0
                if np.linalg.norm(file_emb) > 1e-12 and np.linalg.norm(testcase_emb_vec) > 1e-12:
                     sim_file_mean_testcase = float(np.dot(file_emb, testcase_emb_vec))

                # 5. 更新 DataFrame
                df.at[index, 'bge_similarity_max_testcase'] = sim_max_testcase
                df.at[index, 'bge_similarity_file_mean_testcase'] = sim_file_mean_testcase

    finally:
        os.chdir(original_dir)

    # 6. 保存新的 CSV 文件
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)

    # 确保最终输出的 CSV 包含所有旧列和新列
    df.to_csv(out_csv, index=False, encoding='utf-8-sig')
    print(f"  ✅ 完成 CSV 输出: {out_csv}")


def main():
    try:
        model = SentenceTransformer(EMB_MODEL)
        print(f"模型: {EMB_MODEL}, 维度: {model.get_sentence_embedding_dimension()}")
    except Exception as e:
        print(f"❌ 错误: 无法加载 SentenceTransformer 模型路径 {EMB_MODEL}. 请检查路径是否正确。")
        print(f"详细错误: {e}")
        return

    process_split(TRAIN_IN_CSV, TRAIN_OUT_CSV, model, split_name="train")
    process_split(VAL_IN_CSV, VAL_OUT_CSV, model, split_name="val")
   # process_split(TEST_INCSV, TEST_OUT_CSV, model, split_name="test")

    print("\n🎉 特征增广完成。新的 CSV 文件已生成，包含全部四种 BGE 特征。")


if __name__ == "__main__":
    main()
