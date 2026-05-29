import os
import json
import subprocess
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import joblib

GIT_REPO = r"E:\Averilog\BugFileBR\BugFileBR\iverilog"
INPUT_TRAIN = r"data\train_labeled_1_5.json"
INPUT_VAL = r"data\val_labeled_1_5.json"
OUT_TRAIN_JSON = r"E:\Averilog\code\data\train_labeled_with_code.json"
OUT_VAL_JSON = r"E:\Averilog\code\data\val_labeled_with_code.json"
OUT_TRAIN_CSV = r"E:\Averilog\code\data\train_labeled_with_code.csv"
OUT_VAL_CSV = r"E:\Averilog\code\data\val_labeled_with_code.csv"
VECTORIZER_PKL = r"tfidf\vectorizer_train_commit.pkl"


def git_show_file(commit_id: str, file_path: str) -> str:
    """从指定commit读取文件内容。Git使用/分隔路径。失败返回空串。"""
    try:
        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout
        return ""
    except Exception:
        return ""


def compute_pair_similarity(vectorizer, query_text: str, doc_text: str) -> float:
    """计算单条query与doc的TF-IDF余弦相似度。失败返回0.0。"""
    try:
        X = vectorizer.transform([query_text or "", doc_text or ""])  # 0: query, 1: doc
        sim = cosine_similarity(X[0:1], X[1:2])[0][0]
        return float(sim)
    except Exception:
        return 0.0


def augment_split(input_json_path: str, out_json_path: str, out_csv_path: str):
    """读取标注数据集，注入code_content并计算tfidf_score，输出增强后的JSON与CSV（CSV不含code_content）。"""
    if not os.path.exists(input_json_path):
        raise FileNotFoundError(f"未找到输入文件: {input_json_path}")

    with open(input_json_path, 'r', encoding='utf-8') as f:
        dataset = json.load(f)

    # 加载（或提示）全局向量器
    if not os.path.exists(VECTORIZER_PKL):
        raise FileNotFoundError(
            f"未找到全局向量器 {VECTORIZER_PKL}，请先运行: python tfidf/fit_global_vectorizer.py")
    vectorizer = joblib.load(VECTORIZER_PKL)

    original_dir = os.getcwd()
    os.chdir(GIT_REPO)

    try:
        rows = []
        # 简单缓存，避免重复git show
        cache = {}

        for bug_id, bug_data in dataset.items():
            message = bug_data.get("message", "")
            commit_id = bug_data.get("commit_id", "")
            samples = bug_data.get("samples")

            # 兼容旧结构（positive/negative分开）
            if samples is None:
                merged = []
                for s in bug_data.get("positive_samples", []):
                    s = dict(s)
                    s["is_true_file"] = True
                    merged.append(s)
                for s in bug_data.get("negative_samples", []):
                    s = dict(s)
                    s["is_true_file"] = False
                    merged.append(s)
                samples = merged
                bug_data["samples"] = samples
                bug_data.pop("positive_samples", None)
                bug_data.pop("negative_samples", None)

            for s in samples:
                file_name = str(s.get("file_name", "")).replace("\\", "/")
                commit_for_row = str(s.get("commit_id", commit_id))
                key = f"{commit_for_row}:{file_name}"

                if key in cache:
                    code = cache[key]
                else:
                    code = git_show_file(commit_for_row, file_name)
                    cache[key] = code

                s["code_content"] = code
                s["tfidf_score"] = compute_pair_similarity(vectorizer, message, code)

                rows.append({
                    "bug_id": bug_id,
                    "file_name": file_name,
                    "modification_count": s.get("modification_count", 0),
                    "is_true_file": s.get("is_true_file", False),
                    "message": message,
                    "commit_id": commit_for_row,
                    "tfidf_score": s["tfidf_score"],
                })

        # 写回增强后的JSON
        # 确保输出目录存在
        os.makedirs(os.path.dirname(out_json_path), exist_ok=True)
        os.makedirs(os.path.dirname(out_csv_path), exist_ok=True)
        
        with open(out_json_path, 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)

        # 导出不含code_content的CSV
        df = pd.DataFrame(rows)
        df.to_csv(out_csv_path, index=False, encoding='utf-8-sig')
        print(f"增强完成: {out_json_path}, {out_csv_path}")

    finally:
        os.chdir(original_dir)


def main():
    augment_split(INPUT_TRAIN, OUT_TRAIN_JSON, OUT_TRAIN_CSV)
    augment_split(INPUT_VAL, OUT_VAL_JSON, OUT_VAL_CSV)
    print("全部完成。")


if __name__ == "__main__":
    main()
