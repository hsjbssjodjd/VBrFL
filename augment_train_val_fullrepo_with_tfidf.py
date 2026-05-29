import os
import json
from typing import Dict, List

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import joblib
import subprocess


# 配置
GIT_REPO = r"/media/oscar6/bigdisk/wkb/FaultLocSim/project/iverilog"
VECTORIZER_PKL = r"tfidf/vectorizer_train_commit.pkl"  # 训练阶段拟合好的全局向量器

# 支持多个数据集
DATASETS = ['train', 'val']

# 输入输出路径模板
IN_JSON_TEMPLATE = r"data/{}_fullrepo_candidates.json"
IN_CSV_TEMPLATE = r"data/{}_fullrepo_candidates.csv"
OUT_JSON_TEMPLATE = r"data/{}_fullrepo_candidates_tfidf.json"
OUT_CSV_TEMPLATE = r"data/{}_fullrepo_candidates_tfidf.csv"


def git_show_file(commit_id: str, file_path: str) -> str:
    try:
        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=GIT_REPO)
        if result.returncode == 0:
            return result.stdout
        return ""
    except Exception:
        return ""


def process_dataset(dataset_name: str):
    """处理单个数据集，添加 TF-IDF 特征"""
    print(f"\n处理 {dataset_name} 数据集的 TF-IDF 特征...")
    
    in_json = IN_JSON_TEMPLATE.format(dataset_name)
    in_csv = IN_CSV_TEMPLATE.format(dataset_name)
    out_json = OUT_JSON_TEMPLATE.format(dataset_name)
    out_csv = OUT_CSV_TEMPLATE.format(dataset_name)
    
    if not os.path.exists(in_json):
        print(f"⚠️  跳过 {dataset_name}: 输入文件不存在 {in_json}")
        return
    
    # 加载向量器
    if not os.path.exists(VECTORIZER_PKL):
        print(f"❌ 向量器文件不存在: {VECTORIZER_PKL}")
        return
    
    vectorizer = joblib.load(VECTORIZER_PKL)
    print(f"  📊 加载向量器: 词汇量 {len(vectorizer.vocabulary_)}")
    
    # 加载数据
    with open(in_json, 'r', encoding='utf-8') as f:
        dataset = json.load(f)
    
    csv_rows: List[Dict] = []
    
    # 进入Git仓库目录
    original_dir = os.getcwd()
    os.chdir(GIT_REPO)
    try:
        for bug_id, bug_data in dataset.items():
            message = bug_data.get("message", "")
            commit_id = bug_data.get("commit_id", "")
            
            # 对每个候选文件计算 TF-IDF 相似度
            for candidate in bug_data.get("candidates", []):
                file_name = candidate.get("file_name", "")
                
                # 获取文件内容
                content = git_show_file(commit_id, file_name)
                if not content:
                    candidate["tfidf_score"] = 0.0
                else:
                    # 计算 TF-IDF 相似度
                    try:
                        X = vectorizer.transform([message, content])
                        sim = cosine_similarity(X[0:1], X[1:2])[0][0]
                        candidate["tfidf_score"] = float(sim)
                    except Exception as e:
                        print(f"  ⚠️  TF-IDF 计算失败 {bug_id}/{file_name}: {e}")
                        candidate["tfidf_score"] = 0.0
                
                # 构建 CSV 行
                csv_rows.append({
                    "bug_id": bug_id,
                    "file_name": file_name,
                    "modification_count": candidate.get("modification_count", 0),
                    "is_true_file": candidate.get("is_true_file", False),
                    "commit_id": commit_id,
                    "tfidf_score": candidate["tfidf_score"],
                })
    
    finally:
        os.chdir(original_dir)
    
    # 保存结果
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)
    
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    cols = ["bug_id", "file_name", "modification_count", "is_true_file", "commit_id", "tfidf_score"]
    pd.DataFrame(csv_rows, columns=cols).to_csv(out_csv, index=False, encoding="utf-8-sig")
    
    print(f"  ✅ 完成: {out_json}")
    print(f"  ✅ 完成: {out_csv}")
    print(f"  📊 统计: {len(dataset)} 个 bug, {len(csv_rows)} 个候选文件")


def main():
    for dataset_name in DATASETS:
        process_dataset(dataset_name)
    
    print("\n🎉 所有数据集的 TF-IDF 特征处理完成！")


if __name__ == "__main__":
    main()
