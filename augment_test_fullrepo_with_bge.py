import os
import json
from typing import List, Tuple, Dict

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from datetime import datetime
import subprocess

'''
# Git 仓库根目录（用于按 commit 提取代码）
GIT_REPO =  r"/media/oscar6/6F682A90B86D8F9F1/wkb/FaultLocSim/project/iverilog"

# 输入（带 candidates 结构、并已包含 tfidf_score）
IN_JSON = r"data/test_fullrepo_candidates_tfidf.json"

# 输出（去掉 message 字段，减小体积）
OUT_JSON = r"data/test_fullrepo_candidates_bge.json"
OUT_CSV = r"data/test_fullrepo_candidates_bge.csv"

# 向量与元数据
EMB_BASE_DIR = r"embeddings/bge_m3"
BUG_EMB_DIR = os.path.join(EMB_BASE_DIR, "bugs")
MANIFEST_DIR = r"manifests"
MANIFEST_PATH = os.path.join(MANIFEST_DIR, "bge_m3_test_run.json")
'''
GIT_REPO =  r"/media/oscar6/6F682A90B86D8F9F2/wkb/FaultLocSim/project/verilator"

# 输入（带 candidates 结构、并已包含 tfidf_score）
IN_JSON = r"data_Verilator/test_fullrepo_candidates_tfidf.json"

# 输出（去掉 message 字段，减小体积）
OUT_JSON = r"data_Verilator/Verilator_test_fullrepo_candidates_bge.json"
OUT_CSV = r"data_Verilator/Verilator_test_fullrepo_candidates_bge.csv"

# 向量与元数据
EMB_BASE_DIR = r"embeddings/bge_m3"
BUG_EMB_DIR = os.path.join(EMB_BASE_DIR, "bugs")
MANIFEST_DIR = r"data_Verilator/manifests"
MANIFEST_PATH = os.path.join(MANIFEST_DIR, "bge_m3_test_run.json")

# 模型名称（bge-m3，向量维度通常为1024）
EMB_MODEL =  r"/media/oscar6/6F682A90B86D8F9F2/wkb/code/bge-m3"


# 分块参数
CHUNK_SIZE = 4000
CHUNK_OVERLAP = 400


def l2_normalize(vecs: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-12
    return vecs / norms


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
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
    if not texts:
        return np.zeros((0, model.get_sentence_embedding_dimension()), dtype=np.float32)
    emb = model.encode(texts, normalize_embeddings=False, batch_size=32, convert_to_numpy=True, show_progress_bar=False)
    return l2_normalize(emb.astype(np.float32))


def compute_sample_similarity(model: SentenceTransformer, bug_message: str, code_content: str) -> Tuple[float, np.ndarray]:
    bug_emb = embed_texts(model, [bug_message])  # (1, D)
    if bug_emb.shape[0] == 0:
        return 0.0, np.zeros((model.get_sentence_embedding_dimension(),), dtype=np.float32)

    chunks = chunk_text(code_content)
    if not chunks:
        return 0.0, np.zeros((model.get_sentence_embedding_dimension(),), dtype=np.float32)

    code_chunk_embs = embed_texts(model, chunks)  # (K, D)

    sims = cosine_similarity(bug_emb, code_chunk_embs)[0]  # (K,)
    sim_max = float(np.max(sims))

    file_emb = l2_normalize(np.mean(code_chunk_embs, axis=0, keepdims=True))[0]
    return sim_max, file_emb


def _safe_name(s: str) -> str:
    return s.replace("\\", "__").replace("/", "__").replace(":", "_").replace("*", "_").replace("?", "_")


def _save_file_embedding(split: str, bug_id: str, commit_id: str, file_name: str, file_emb: np.ndarray):
    out_dir = os.path.join(EMB_BASE_DIR, split)
    os.makedirs(out_dir, exist_ok=True)
    fname = f"{_safe_name(bug_id)}__{_safe_name(commit_id)}__{_safe_name(file_name)}.npz"
    out_path = os.path.join(out_dir, fname)
    np.savez_compressed(out_path, file_emb=file_emb.astype(np.float32))


def _save_bug_embedding(bug_id: str, bug_emb: np.ndarray):
    os.makedirs(BUG_EMB_DIR, exist_ok=True)
    out_path = os.path.join(BUG_EMB_DIR, f"{_safe_name(bug_id)}.npz")
    np.savez_compressed(out_path, bug_emb=bug_emb.astype(np.float32))


def _git_show_file(commit_id: str, file_path: str) -> str:
    try:
        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout
        return ""
    except Exception:
        return ""


def write_manifest(model: SentenceTransformer):
    os.makedirs(MANIFEST_DIR, exist_ok=True)
    manifest = {
        "model": EMB_MODEL,
        "dimension": int(model.get_sentence_embedding_dimension()),
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "emb_base_dir": EMB_BASE_DIR,
        "bug_emb_dir": BUG_EMB_DIR,
        "created_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    with open(MANIFEST_PATH, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"写入清单: {MANIFEST_PATH}")


def main():
    if not os.path.exists(IN_JSON):
        raise FileNotFoundError(f"未找到输入文件: {IN_JSON}")

    with open(IN_JSON, 'r', encoding='utf-8') as f:
        dataset = json.load(f)

    model = SentenceTransformer(EMB_MODEL)
    print(f"模型: {EMB_MODEL}, 维度: {model.get_sentence_embedding_dimension()}")
    write_manifest(model)

    rows: List[Dict] = []

    # 进入Git仓库，按commit提取缺失的代码
    original_dir = os.getcwd()
    os.chdir(GIT_REPO)
    try:
        for bug_id, bug_data in dataset.items():
            message = bug_data.get("message", "")
            commit_id = bug_data.get("commit_id", "")

            # 计算并保存 bug_emb（一次/bug）
            bug_emb = embed_texts(model, [message])  # (1, D)
            bug_emb_vec = bug_emb[0] if bug_emb.shape[0] else np.zeros((model.get_sentence_embedding_dimension(),), dtype=np.float32)
            _save_bug_embedding(bug_id, bug_emb_vec)

            candidates = bug_data.get("candidates", [])
            for c in candidates:
                code = c.get("code_content", "")
                file_name = str(c.get("file_name", "")).replace("\\", "/")
                if not code and commit_id and file_name:
                    code = _git_show_file(commit_id, file_name)
                    c["code_content"] = code  # 可保留，便于复现

                sim_max, file_emb = compute_sample_similarity(model, message, code)
                c["bge_similarity_max_chunk"] = sim_max

                if np.linalg.norm(file_emb) > 0 and np.linalg.norm(bug_emb_vec) > 0:
                    sim_file_mean = float(np.dot(file_emb, bug_emb_vec) / (np.linalg.norm(file_emb) * np.linalg.norm(bug_emb_vec)))
                else:
                    sim_file_mean = 0.0
                c["bge_similarity_file_mean"] = sim_file_mean

                _save_file_embedding("test", bug_id, commit_id, file_name, file_emb)

                rows.append({
                    "bug_id": bug_id,
                    "file_name": c.get("file_name"),
                    "modification_count": c.get("modification_count", 0),
                    "is_true_file": c.get("is_true_file", False),
                    "commit_id": commit_id,
                    "tfidf_score": c.get("tfidf_score", 0.0),
                    "bge_similarity_max_chunk": sim_max,
                    "bge_similarity_file_mean": sim_file_mean,
                })

            # 去掉 message 减小体积
            if "message" in bug_data:
                del bug_data["message"]

            # 同时去掉 candidates 内的 code_content 以减小文件大小（如有）
            for c in candidates:
                if "code_content" in c:
                    del c["code_content"]

    finally:
        os.chdir(original_dir)

    # 写回 JSON（无 message，candidates 也无 code_content）
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    # 写 CSV（不包含 message 列）
    df = pd.DataFrame(rows)
    df.to_csv(OUT_CSV, index=False, encoding='utf-8-sig')
    print(f"完成: {OUT_JSON}, {OUT_CSV}")


if __name__ == "__main__":
    main()


