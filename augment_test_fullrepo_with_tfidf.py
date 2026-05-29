import os
import json
from typing import Dict, List

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import joblib
import subprocess


# 配置
GIT_REPO = r"E:\Averilog\BugFileBR\BugFileBR\iverilog"
VECTORIZER_PKL = r"tfidf\vectorizer_train_commit.pkl"  # 训练阶段拟合好的全局向量器

IN_JSON = r"data\test_fullrepo_candidates.json"
IN_CSV = r"data\test_fullrepo_candidates.csv"

OUT_JSON = r"data\test_fullrepo_candidates_tfidf.json"
OUT_CSV = r"data\test_fullrepo_candidates_tfidf.csv"


def git_show_file(commit_id: str, file_path: str) -> str:
    try:
        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout
        return ""
    except Exception:
        return ""


def compute_pair_similarity(vectorizer, bug_text: str, code_text: str) -> float:
    if not bug_text or not code_text:
        return 0.0
    try:
        bug_vec = vectorizer.transform([bug_text])
        code_vec = vectorizer.transform([code_text])
        sim = cosine_similarity(bug_vec, code_vec)[0, 0]
        return float(sim)
    except Exception:
        return 0.0


def main():
    if not os.path.exists(IN_JSON) or not os.path.exists(IN_CSV):
        raise FileNotFoundError("未找到输入候选文件，请先运行 build_test_fullrepo_candidates.py")

    # 加载向量器（只 transform，不允许在测试集上 fit）
    if not os.path.exists(VECTORIZER_PKL):
        raise FileNotFoundError(f"未找到向量器: {VECTORIZER_PKL}")
    vectorizer = joblib.load(VECTORIZER_PKL)

    # 加载候选 JSON
    with open(IN_JSON, "r", encoding="utf-8") as f:
        dataset: Dict[str, Dict] = json.load(f)

    # 切换到 Git 仓库
    original_dir = os.getcwd()
    os.chdir(GIT_REPO)
    try:
        # 遍历每个 bug，补齐缺失 code_content，计算 tfidf_score
        for bug_id, bug_data in dataset.items():
            message = bug_data.get("message", "")
            commit_id = bug_data.get("commit_id", "")
            candidates: List[Dict] = bug_data.get("candidates", [])

            for c in candidates:
                code = c.get("code_content", "")
                file_name = str(c.get("file_name", "")).replace("\\", "/")
                if not code and commit_id and file_name:
                    code = git_show_file(commit_id, file_name)
                    c["code_content"] = code

                c["tfidf_score"] = compute_pair_similarity(vectorizer, message, code)

    finally:
        os.chdir(original_dir)

    # 写回 JSON
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    # 同步生成/更新 CSV
    rows: List[Dict] = []
    for bug_id, bug_data in dataset.items():
        message = bug_data.get("message", "")
        commit_id = bug_data.get("commit_id", "")
        for c in bug_data.get("candidates", []):
            rows.append({
                "bug_id": bug_id,
                "file_name": c.get("file_name", ""),
                "modification_count": c.get("modification_count", 0),
                "is_true_file": c.get("is_true_file", False),
                "message": message,
                "commit_id": commit_id,
                "tfidf_score": c.get("tfidf_score", 0.0),
            })

    cols = [
        "bug_id", "file_name", "modification_count", "is_true_file",
        "message", "commit_id", "tfidf_score",
    ]
    pd.DataFrame(rows, columns=cols).to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    print(f"完成: {OUT_JSON}\n完成: {OUT_CSV}")


if __name__ == "__main__":
    main()


