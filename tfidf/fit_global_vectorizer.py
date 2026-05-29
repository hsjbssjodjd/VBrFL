#将bug报告和代码文件构建词典
import os
import json
import subprocess
from typing import List

from sklearn.feature_extraction.text import TfidfVectorizer
import joblib

GIT_REPO = r"E:\Averilog\BugFileBR\BugFileBR\iverilog"
INPUT_TRAIN_JSON = r"data\train_labeled_1_5.json"
OUT_VECTORIZER = r"tfidf\vectorizer_train_commit.pkl"


def git_show_file(commit_id: str, file_path: str) -> str:
    try:
        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout
        return ""
    except Exception:
        return ""


def ensure_code_content(dataset: dict) -> List[str]:
    """保证训练集每条样本有code_content，返回用于拟合的语料列表（message与code拼接）"""
    original_dir = os.getcwd()
    os.chdir(GIT_REPO)

    try:
        corpus: List[str] = []
        for bug_id, bug_data in dataset.items():
            message = bug_data.get("message", "") or ""
            samples = bug_data.get("samples")

            # 兼容旧结构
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
                code = s.get("code_content")
                if not code:
                    file_name = str(s.get("file_name", "")).replace("\\", "/")
                    commit_for_row = str(s.get("commit_id", bug_data.get("commit_id", "")))
                    code = git_show_file(commit_for_row, file_name)
                    s["code_content"] = code
                corpus.append((message or "") + "\n" + (code or ""))
        return corpus
    finally:
        os.chdir(original_dir)


def main():
    if not os.path.exists(INPUT_TRAIN_JSON):
        raise FileNotFoundError(f"未找到训练集JSON: {INPUT_TRAIN_JSON}")

    with open(INPUT_TRAIN_JSON, 'r', encoding='utf-8') as f:
        train_dataset = json.load(f)

    corpus = ensure_code_content(train_dataset)

    # 拟合全局向量器
    vectorizer = TfidfVectorizer(max_features=50000, stop_words='english', ngram_range=(1, 2))
    vectorizer.fit(corpus)

    os.makedirs(os.path.dirname(OUT_VECTORIZER), exist_ok=True)
    joblib.dump(vectorizer, OUT_VECTORIZER)
    print(f"已保存向量器: {OUT_VECTORIZER}")


if __name__ == "__main__":
    main()
