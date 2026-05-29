#只用 训练集的 bug 报告 （100个）+ 所有代码文件（485个） 构建词典。
import os
import json
import glob
import pickle
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# 路径配置
BUG_DIR = r"E:\Averilog\BugFileBR\BugFileBR\iverlog_bug_reports"
SRC_DIR = r"E:\Averilog\iverilog_cpp_files"
TRAIN_CSV = r"E:\Averilog\BugFileBR\iverilog_train.csv"
VECTORIZER_PATH = "tfidf_vectorizer.pkl"  # 词典保存路径

def load_source_files(src_dir):
    """加载所有C/C++源代码文件"""
    exts = [".c", ".cc", ".cpp"]
    docs, paths = [], []
    
    print(f"正在扫描源代码目录: {src_dir}")
    
    for ext in exts:
        pattern = os.path.join(src_dir, f"**/*{ext}")
        files = glob.glob(pattern, recursive=True)
        print(f"找到 {len(files)} 个 {ext} 文件")
        
        for file in files:
            try:
                with open(file, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                    if content.strip():
                        docs.append(content)
                        paths.append(file)
            except Exception as e:
                print(f"读取文件失败: {file} - {str(e)}")
    
    print(f"成功加载 {len(docs)} 个源代码文件")
    return paths, docs

def load_bug_reports(bug_dir, bug_ids=None):
    """加载指定bug报告，如果bug_ids为None则加载所有"""
    bug_docs, loaded_bug_ids = [], []
    
    if bug_ids is None:
        bug_folders = glob.glob(os.path.join(bug_dir, "*"))
        bug_ids = [os.path.basename(folder) for folder in bug_folders]
    
    print(f"正在加载 {len(bug_ids)} 个bug报告...")
    
    for bug_id in bug_ids:
        bug_file = os.path.join(bug_dir, bug_id, f"bug_report_{bug_id}.json")
        
        if os.path.exists(bug_file):
            try:
                print(f"正在加载bug报告: {bug_file}")
                with open(bug_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    title = data.get("title", "")
                    body = data.get("body", "")
                    text = f"{title} {body}".strip()
                    
                    if text:
                        bug_docs.append(text)
                        loaded_bug_ids.append(bug_id)
            except Exception as e:
                print(f"读取bug报告失败: {bug_file} - {str(e)}")
        else:
            print(f"bug报告文件不存在: {bug_file}")
    
    print(f"成功加载 {len(bug_docs)} 个bug报告")
    return loaded_bug_ids, bug_docs

def create_improved_vectorizer():
    """创建改进的TF-IDF向量化器"""
    # 代码特定的停用词
    code_stop_words = {
        'include', 'using', 'namespace', 'std', 'int', 'char', 'void', 'return',
        'if', 'else', 'for', 'while', 'do', 'switch', 'case', 'break', 'continue',
        'class', 'struct', 'public', 'private', 'protected', 'static', 'const',
        'new', 'delete', 'this', 'true', 'false', 'null', 'nullptr'
    }
    
    # 合并英文停用词和代码停用词
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    all_stop_words = list(ENGLISH_STOP_WORDS) + list(code_stop_words)
    
    vectorizer = TfidfVectorizer(
        max_features=50000,
        stop_words=all_stop_words,  # 使用自定义停用词
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95,
        lowercase=True,  # 转换为小写
        strip_accents='unicode',  # 去除重音符号
        token_pattern=r'\b[a-zA-Z_][a-zA-Z0-9_]*\b'  # 改进的token模式
    )
    
    return vectorizer

def save_vectorizer(vectorizer, path):
    """保存向量化器"""
    with open(path, 'wb') as f:
        pickle.dump(vectorizer, f)
    print(f"向量化器已保存到: {path}")

def load_vectorizer(path):
    """加载向量化器"""
    if os.path.exists(path):
        with open(path, 'rb') as f:
            vectorizer = pickle.load(f)
        print(f"向量化器已从 {path} 加载")
        return vectorizer
    return None

def build_tfidf_features_improved():
    """构建TF-IDF特征（改进版本，支持词典保存/加载）"""
    print("=== 开始构建TF-IDF特征（改进版本）===")
    
    # 1. 加载训练集标签
    if os.path.exists(TRAIN_CSV):
        train_df = pd.read_csv(TRAIN_CSV)
        train_bug_ids = train_df['issue_id'].astype(str).unique().tolist()
        print(f"从训练集加载了 {len(train_bug_ids)} 个bug ID")
    else:
        print("警告: 未找到训练集文件，将使用所有数据（不推荐）")
        train_bug_ids = None
    
    # 2. 加载所有源代码文件
    file_paths, code_docs = load_source_files(SRC_DIR)
    
    # 3. 加载训练集bug报告
    train_bug_ids, train_bug_docs = load_bug_reports(BUG_DIR, train_bug_ids)
    
    if not code_docs or not train_bug_docs:
        print("错误: 没有找到有效的源代码文件或训练集bug报告")
        return
    
    # 4. 检查是否已有保存的向量化器
    vectorizer = load_vectorizer(VECTORIZER_PATH)
    
    if vectorizer is None:
        print("正在训练新的TF-IDF向量化器...")
        vectorizer = create_improved_vectorizer()
        vectorizer.fit(code_docs + train_bug_docs)
        save_vectorizer(vectorizer, VECTORIZER_PATH)
    else:
        print("使用已保存的向量化器")
    
    # 5. 转换训练集数据
    print("正在转换训练集数据...")
    train_file_vecs = vectorizer.transform(code_docs)
    train_bug_vecs = vectorizer.transform(train_bug_docs)
    
    print(f"词典大小: {len(vectorizer.vocabulary_)}")
    print(f"源代码向量维度: {train_file_vecs.shape}")
    print(f"Bug报告向量维度: {train_bug_vecs.shape}")
    
    # 6. 构建训练集特征
    print("正在构建训练集TF-IDF特征...")
    train_rows = []
    
    for i, bug_id in enumerate(train_bug_ids):
        if i % 10 == 0:
            print(f"训练集处理进度: {i+1}/{len(train_bug_ids)}")
        
        sim_scores = cosine_similarity(train_bug_vecs[i], train_file_vecs).flatten()
        
        for j, file_path in enumerate(file_paths):
            # 计算相对于源代码根目录的路径
            rel_path = os.path.relpath(file_path, SRC_DIR)
            train_rows.append({
                "bug_id": bug_id,
                "file_path": file_path,
                "tfidf_score": float(sim_scores[j]),
                "file_name": rel_path,  # 使用相对路径作为文件名
                "split": "train"
            })
    
    # 7. 处理验证集和测试集
    val_rows, test_rows = [], []
    
    for split_name, csv_file in [("val", "iverilog_val.csv"), ("test", "iverilog_test.csv")]:
        csv_path = os.path.join(os.path.dirname(TRAIN_CSV), csv_file)
        if os.path.exists(csv_path):
            print(f"正在处理{split_name}集...")
            split_df = pd.read_csv(csv_path)
            split_bug_ids = split_df['issue_id'].astype(str).unique().tolist()
            
            split_bug_ids, split_bug_docs = load_bug_reports(BUG_DIR, split_bug_ids)
            
            if split_bug_docs:
                split_bug_vecs = vectorizer.transform(split_bug_docs)
                
                for i, bug_id in enumerate(split_bug_ids):
                    sim_scores = cosine_similarity(split_bug_vecs[i], train_file_vecs).flatten()
                    
                    for j, file_path in enumerate(file_paths):
                        # 计算相对于源代码根目录的路径
                        rel_path = os.path.relpath(file_path, SRC_DIR)
                        row = {
                            "bug_id": bug_id,
                            "file_path": file_path,
                            "tfidf_score": float(sim_scores[j]),
                            "file_name": rel_path,  # 使用相对路径作为文件名
                            "split": split_name
                        }
                        
                        if split_name == "val":
                            val_rows.append(row)
                        else:
                            test_rows.append(row)
    
    # 8. 保存结果
    all_rows = train_rows + val_rows + test_rows
    df = pd.DataFrame(all_rows)
    
    for split in ["train", "val", "test"]:
        split_df = df[df['split'] == split]
        if not split_df.empty:
            output_file = f"tfidf_features_{split}_improved.csv"
            split_df.to_csv(output_file, index=False)
            print(f"{split}集特征已保存到: {output_file} ({len(split_df)} 条记录)")
    
    df.to_csv("tfidf_features_all_improved.csv", index=False)
    
    print(f"\n=== TF-IDF特征构建完成 ===")
    print(f"总共生成 {len(df)} 个 (bug, file) 对")
    print(f"相似度分数范围: {df['tfidf_score'].min():.4f} - {df['tfidf_score'].max():.4f}")
    
    return df

if __name__ == "__main__":
    build_tfidf_features_improved()


'''
产生的结果：csv文件 
列名	含义	示例
bug_id	Bug报告编号	"756", "632", "298"
file_path	源代码文件完整路径	"E:\Averilog\iverilog_cpp_files\elaborate.cc"
tfidf_score	TF-IDF余弦相似度分数	0.1234 (0-1之间)
file_name	相对路径文件名	"elaborate.cc", "ivtest\vpi\memmon.c"
split	数据集分割	"train", "val", "test"
'''