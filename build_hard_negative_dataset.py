import os
import json
import math
import subprocess
from typing import Dict, List, Tuple, Set

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import joblib

# 路径配置
GIT_REPO = r"/media/oscar6/6F682A90B86D8F9F2/wkb/FaultLocSim/project/iverilog"
TRAIN_SPLIT = r"data/iverilog_train.csv"
VAL_SPLIT = r"data/iverilog_val.csv"
BUG_ORG = r"data/Iverilog_Bug_organized.csv"  # 提取真实错误文件列表
VECTORIZER_PKL = r"tfidf/vectorizer_train_commit.pkl"
GIT_MOD_JSON = r"data/git_modifications.json"

# 输出
OUT_TRAIN_JSON = r"data/train_hardneg_1_40.json"
OUT_VAL_JSON = r"data/val_hardneg_1_40.json"
OUT_TRAIN_CSV = r"data/train_hardneg_1_40.csv"
OUT_VAL_CSV = r"data/val_hardneg_1_40.csv"

# 采样参数
HARD_NEGATIVE_RATIO = 1.0
MAX_ZERO_ZERO_RATIO = 0.30
HARD_TFIDF_WEIGHT = 0.6
HARD_MOD_WEIGHT = 0.3
HARD_DIR_BONUS = 0.1


def parse_true_files_map() -> Dict[str, List[str]]:
    df = pd.read_csv(BUG_ORG)
    mp: Dict[str, List[str]] = {}
    for _, r in df.iterrows():
        bug_id = str(r['issue_id'])
        files_str = str(r.get('files', ''))
        files = []
        for part in str(files_str).split(';'):
            files.extend([x.strip().replace('\\', '/').replace(' ', '') for x in part.split(',') if x.strip()])
        mp[bug_id] = files
    return mp


def load_git_modifications() -> Dict[str, Dict[str, int]]:
    """返回 bug_id -> { repo_rel_path : modification_count } 的映射。"""
    if not os.path.exists(GIT_MOD_JSON):
        return {}
    with open(GIT_MOD_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)
    bug_to_mods: Dict[str, Dict[str, int]] = {}
    for bug_id, payload in data.items():
        mods = payload.get('modifications', {}) or {}
        # 规范为正斜杠
        norm_mods = {p.replace('\\', '/'): int(c or 0) for p, c in mods.items()}
        bug_to_mods[str(bug_id)] = norm_mods
    return bug_to_mods


def get_repo_files_at_commit(commit_id: str) -> List[str]:
    cmd = ['git', 'ls-tree', '-r', '--name-only', commit_id]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        return []
    files = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    # 只保留代码文件
    return [f for f in files if f.endswith(('.c', '.cc', '.cpp'))]


def git_show_file(commit_id: str, file_path: str) -> str:
    try:
        cmd = ['git', 'show', f'{commit_id}:{file_path}']
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return result.stdout
        return ''
    except Exception:
        return ''


def is_true_file(file_path: str, true_list: List[str]) -> bool:
    f = file_path.replace('\\', '/')
    for t in true_list or []:
        t = t.replace('\\', '/')
        if f == t or f.endswith(t) or t in f or os.path.basename(f) == os.path.basename(t):
            return True
        
    return False


def ensure_train_corpus(train_df: pd.DataFrame, true_map: Dict[str, List[str]],
                        bug_to_mods: Dict[str, Dict[str, int]]) -> Tuple[Dict[str, dict], List[str]]:
    """为训练或验证集注入代码，返回 per-bug 样本与用于拟合的语料列表（仅训练集使用）。"""
    corpus: List[str] = []
    result: Dict[str, dict] = {}

    for _, br in train_df.iterrows():
        bug_id = str(br['issue_id'])
        commit_id = str(br['commit_id'])
        message = str(br.get('message', ''))
        files = get_repo_files_at_commit(commit_id)
        true_files = true_map.get(bug_id, [])
        mods_map = bug_to_mods.get(bug_id, {})

        samples: List[dict] = []
        for f in files:
            code = git_show_file(commit_id, f)
            if not code:
                continue
            modification_count = int(mods_map.get(f, 0))
            samples.append({
                'file_name': f,
                'code_content': code,
                'is_true_file': is_true_file(f, true_files),
                'commit_id': commit_id,
                'message': message,
                'modification_count': modification_count,
            })
            # 仅训练集用于拟合
            corpus.append(message + "\n" + code)

        if samples:
            result[bug_id] = {
                'bug_id': bug_id,
                'commit_id': commit_id,
                'message': message,
                'samples': samples,
            }

    return result, corpus


def fit_global_vectorizer(corpus: List[str]) -> TfidfVectorizer:
    vectorizer = TfidfVectorizer(max_features=50000, stop_words='english', ngram_range=(1, 2))
    vectorizer.fit(corpus)
    os.makedirs(os.path.dirname(VECTORIZER_PKL), exist_ok=True)
    joblib.dump(vectorizer, VECTORIZER_PKL)
    return vectorizer


def compute_scores_for_split(split_map: Dict[str, dict], vectorizer: TfidfVectorizer):
    for bug_id, bug in split_map.items():
        msg = bug.get('message', '')
        for s in bug['samples']:
            X = vectorizer.transform([msg, s.get('code_content', '')])
            sim = cosine_similarity(X[0:1], X[1:2])[0][0]
            s['tfidf_score'] = float(sim)


def _same_dir_bonus(candidate_file: str, positive_files: Set[str]) -> int:
    try:
        cand_dir = '/'.join(candidate_file.split('/')[:-1])
        if not cand_dir:
            return 0
        for pf in positive_files:
            if '/'.join(pf.split('/')[:-1]) == cand_dir:
                return 1
        return 0
    except Exception:
        return 0


def _rank_negatives(cands: List[dict], positive_files: Set[str]) -> List[Tuple[float, dict]]:
    ranked: List[Tuple[float, dict]] = []
    # 归一化修改次数
    mod_logs = [math.log1p(max(0, int(s.get('modification_count', 0)))) for s in cands]
    mod_max = max(mod_logs) if mod_logs else 1.0
    for s, mlog in zip(cands, mod_logs):
        tfidf_norm = float(s.get('tfidf_score', 0.0) or 0.0)
        mod_norm = (mlog / mod_max) if mod_max > 0 else 0.0
        dir_bonus = _same_dir_bonus(s['file_name'], positive_files)
        score = HARD_TFIDF_WEIGHT * tfidf_norm + HARD_MOD_WEIGHT * mod_norm + HARD_DIR_BONUS * dir_bonus
        ranked.append((score, s))
    ranked.sort(key=lambda x: x[0], reverse=True)
    return ranked


def hard_sample_for_bug(bug: dict) -> Tuple[dict, List[dict]]:
    samples = bug['samples']
    pos = [s for s in samples if s['is_true_file']]
    neg = [s for s in samples if not s['is_true_file'] and s.get('code_content')]

    if not pos:
        return None, []

    # 全零特征标记
    for s in neg:
        s['zero_zero'] = (float(s.get('tfidf_score', 0.0) or 0.0) <= 0.0) and (int(s.get('modification_count', 0) or 0) <= 0)

    positive_files = set([s['file_name'] for s in pos])
    ranked = _rank_negatives(neg, positive_files)

    target_neg = 40 * len(pos)
    hard_cap = int(min(len(ranked), target_neg * HARD_NEGATIVE_RATIO))
    hard_part = [s for _, s in ranked[:hard_cap]]

    # 限制全零占比
    max_zero = int(MAX_ZERO_ZERO_RATIO * target_neg)
    hard_non_zero = [s for s in hard_part if not s['zero_zero']]
    hard_zero = [s for s in hard_part if s['zero_zero']][:max(0, max_zero - len(hard_non_zero))]
    selected = hard_non_zero + hard_zero

    if len(selected) < target_neg:
        remain = target_neg - len(selected)
        pool = [s for s in neg if s not in selected]
        pool_non_zero = [s for s in pool if not s['zero_zero']]
        fill = pool_non_zero[:remain]
        if len(fill) < remain:
            still = remain - len(fill)
            pool_zero = [s for s in pool if s['zero_zero']][:still]
            fill += pool_zero
        selected += fill

    # 组装结果
    bug_entry = {
        'bug_id': bug['bug_id'],
        'commit_id': bug['commit_id'],
        'message': bug['message'],
        'samples': []
    }
    rows: List[dict] = []

    def _append(s: dict):
        item = {
            'bug_id': bug['bug_id'],
            'file_name': s['file_name'],
            'modification_count': int(s.get('modification_count', 0) or 0),
            'is_true_file': bool(s['is_true_file']),
            'message': bug['message'],
            'commit_id': bug['commit_id'],
            'tfidf_score': float(s.get('tfidf_score', 0.0) or 0.0),
        }
        bug_entry['samples'].append({k: item[k] for k in ['file_name', 'modification_count', 'is_true_file', 'commit_id', 'tfidf_score']} )
        rows.append(item)

    for s in pos:
        _append(s)
    for s in selected:
        _append(s)

    return bug_entry, rows


def build_split(split_csv: str, vectorizer: TfidfVectorizer = None) -> Tuple[Dict[str, dict], List[dict]]:
    df = pd.read_csv(split_csv)
    true_map = parse_true_files_map()
    bug_to_mods = load_git_modifications()

    original_dir = os.getcwd()
    os.chdir(GIT_REPO)
    try:
        split_map: Dict[str, dict] = {}
        corpus: List[str] = []

        # 先注入代码并带上修改次数
        split_map, corpus = ensure_train_corpus(df, true_map, bug_to_mods)

        # 训练集：拟合向量器；验证集：复用
        if vectorizer is None:
            vectorizer = fit_global_vectorizer(corpus)
        compute_scores_for_split(split_map, vectorizer)

        # 困难采样
        out_json: Dict[str, dict] = {}
        out_rows: List[dict] = []
        for bug_id, bug in split_map.items():
            be, rows = hard_sample_for_bug(bug)
            if be is None:
                continue
            out_json[bug_id] = be
            out_rows.extend(rows)

        return out_json, out_rows
    finally:
        os.chdir(original_dir)


def main():
    # 训练集
    train_json, train_rows = build_split(TRAIN_SPLIT, vectorizer=None)
    # 复用训练向量器
    vectorizer = joblib.load(VECTORIZER_PKL)
    # 验证集
    val_json, val_rows = build_split(VAL_SPLIT, vectorizer=vectorizer)

    os.makedirs('data', exist_ok=True)
    with open(OUT_TRAIN_JSON, 'w', encoding='utf-8') as f:
        json.dump(train_json, f, indent=2, ensure_ascii=False)
    with open(OUT_VAL_JSON, 'w', encoding='utf-8') as f:
        json.dump(val_json, f, indent=2, ensure_ascii=False)
    pd.DataFrame(train_rows).to_csv(OUT_TRAIN_CSV, index=False, encoding='utf-8-sig')
    pd.DataFrame(val_rows).to_csv(OUT_VAL_CSV, index=False, encoding='utf-8-sig')

    print(f"完成：训练 bugs={len(train_json)} 样本={len(train_rows)} 输出: {OUT_TRAIN_JSON}, {OUT_TRAIN_CSV}")
    print(f"完成：验证 bugs={len(val_json)} 样本={len(val_rows)} 输出: {OUT_VAL_JSON}, {OUT_VAL_CSV}")


if __name__ == "__main__":
    main()
