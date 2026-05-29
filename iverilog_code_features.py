
import os
import json
import subprocess
import pandas as pd
import re
from tree_sitter import Language, Parser
import tree_sitter_cpp

# =============================
# 初始化 C++ AST 解析器
# =============================

CPP_LANGUAGE = Language(tree_sitter_cpp.language())

parser = Parser()
parser.language = CPP_LANGUAGE

# =============================
# 配置
# =============================

#GIT_REPO = "/media/oscar6/6F682A90B86D8F9F1/wkb/FaultLocSim/project/iverilog"
#
#SPLITS = ["train", "val", "test"]
#CANDIDATES_JSON_TMPL = "data/{}_fullrepo_candidates.json"
#OUT_CSV_TMPL = "Verfeature/{}_fullrepo_file_ast_stage_features.csv"

GIT_REPO = "/media/oscar6/6F682A90B86D8F9F2/wkb/FaultLocSim/project/verilator"

SPLITS = ["train", "val", "test"]
CANDIDATES_JSON_TMPL = "data_Verilator/{}_fullrepo_candidates.json"
OUT_CSV_TMPL = "data_Verilator/Verilator_{}_fullrepo_file_ast_stage_features.csv"
# =============================
# 阶段类型规则（基于类层级）
# =============================

#EXPR_TYPE_PATTERN     = re.compile(r"NetE[A-Za-z]+")
#NETLIST_TYPE_PATTERN  = re.compile(r"(NetNet|Nexus)")
#WIDTH_PATTERN         = re.compile(r"(width|msb|lsb|len|packed)")
#ELAB_PATTERN          = re.compile(r"(scope|instantiate|resolve|task_def)")
#BACKEND_PATTERN       = re.compile(r"(vvp_|emit_vvp|codegen)")
#PARSER_PATTERN        = re.compile(r"(yyparse|yylex|pform_)")
EXPR_TYPE_PATTERN = re.compile(
    r"(Ast(Add|Sub|Mul|Div|Mod|And|Or|Xor|Eq|Neq|Lt|Gt|Sel|Concat|Const))"
)

NETLIST_TYPE_PATTERN = re.compile(
    r"(Ast(Netlist|Var|Scope|NodeModule|Pin))"
)

WIDTH_PATTERN = re.compile(
    r"(width|dtype|msb|lsb|packed|range)"
)

ELAB_PATTERN = re.compile(
    r"(scope|param|instantiate|hier|module)"
)

BACKEND_PATTERN = re.compile(
    r"(V3Emit|V3Sched|CodeGen|EmitC|EmitVerilog)"
)

PARSER_PATTERN = re.compile(
    r"(parse|yyparse|lex|V3Parse|V3Lexer)"
)
# =============================
# Git 读取指定版本文件
# =============================

def git_show_file(commit_id: str, file_path: str) -> str:
    try:
        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=GIT_REPO)
        if result.returncode == 0:
            return result.stdout
        return ""
    except Exception:
        return ""

# =============================
# AST 阶段特征提取（核心）
# =============================

def extract_stage_features_from_code(source_code: str):

    source_bytes = bytes(source_code, "utf8")
    tree = parser.parse(source_bytes)
    root = tree.root_node

    counts = {
        "expr_density": 0,
        "netlist_density": 0,
        "width_density": 0,
        "elab_density": 0,
        "backend_density": 0,
        "parser_density": 0,
    }

    total_tokens = 0

    def traverse(node):
        nonlocal total_tokens

        # 只统计有文本的节点
        if not node.children:

            text = source_bytes[node.start_byte:node.end_byte].decode(
                "utf-8", errors="ignore"
            )

            if text.strip():
                total_tokens += 1

                if EXPR_TYPE_PATTERN.search(text):
                    counts["expr_density"] += 1

                if NETLIST_TYPE_PATTERN.search(text):
                    counts["netlist_density"] += 1

                if WIDTH_PATTERN.search(text):
                    counts["width_density"] += 1

                if ELAB_PATTERN.search(text):
                    counts["elab_density"] += 1

                if BACKEND_PATTERN.search(text):
                    counts["backend_density"] += 1

                if PARSER_PATTERN.search(text):
                    counts["parser_density"] += 1

        for child in node.children:
            traverse(child)

    traverse(root)

    # 归一化（非常重要）
    if total_tokens > 0:
        for k in counts:
            counts[k] = counts[k] / total_tokens

    return counts

# =============================
# 主流程
# =============================

def process_split(split: str):

    in_json = CANDIDATES_JSON_TMPL.format(split)
    out_csv = OUT_CSV_TMPL.format(split)

    if not os.path.exists(in_json):
        print(f"⚠️ {split} 缺少候选文件: {in_json}")
        return

    with open(in_json, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    rows = []

    for bug_id, bug_data in dataset.items():
        commit_id = str(bug_data.get("commit_id", ""))
        candidates = bug_data.get("candidates", [])

        for cand in candidates:
            file_name = cand.get("file_name", "")
            is_true = bool(cand.get("is_true_file", False))
            mod_cnt = int(cand.get("modification_count", 0))

            if not file_name or not commit_id:
                continue

            content = git_show_file(commit_id, file_name)

            if not content.strip():
                features = {
                    "expr_density": 0,
                    "netlist_density": 0,
                    "width_density": 0,
                    "elab_density": 0,
                    "backend_density": 0,
                    "parser_density": 0,
                }
            else:
                try:
                    features = extract_stage_features_from_code(content)
                except Exception:
                    features = {
                        "expr_density": 0,
                        "netlist_density": 0,
                        "width_density": 0,
                        "elab_density": 0,
                        "backend_density": 0,
                        "parser_density": 0,
                    }

            row = {
                "split": split,
                "bug_id": bug_id,
                "commit_id": commit_id,
                "file_name": file_name,
                "is_true_file": is_true,
                "modification_count": mod_cnt,
            }

            row.update(features)
            rows.append(row)

    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")

    print(f"✅ {split} 完成，共 {len(df)} 行 → {out_csv}")

# =============================
# 入口
# =============================

def main():
    for split in SPLITS:
        process_split(split)

if __name__ == "__main__":
    main()
'''
import os
import json
import subprocess
import pandas as pd
import re
from tree_sitter import Language, Parser
import tree_sitter_cpp

# =============================
# 初始化解析器 (保持不变)
# =============================
CPP_LANGUAGE = Language(tree_sitter_cpp.language())
parser = Parser()
parser.language = CPP_LANGUAGE

#GIT_REPO = "/media/oscar6/6F682A90B86D8F9F1/wkb/FaultLocSim/project/iverilog"
#RULES = {
#    "expr_density": re.compile(r"NetE[A-Za-z]+"),
#    "netlist_density": re.compile(r"(NetNet|Nexus)"),
#    "width_density": re.compile(r"(width|msb|lsb|len|packed)"),
#    "elab_density": re.compile(r"(scope|instantiate|resolve|task_def)"),
#}
GIT_REPO = "/media/oscar6/6F682A90B86D8F9F2/wkb/FaultLocSim/project/verilator"
RULES = {
	"expr_density": re.compile(r"(AstAdd|AstSub|AstMul|AstDiv|AstNode)"),
	"netlist_density" : re.compile(r"(AstVar|AstAssign|AstWire)"),
	"width_density" : re.compile(r"(width|dtype|bit|msb|lsb)"),
	 "elab_density": re.compile(r"(link|resolve|scope|param)"),

}
# =============================
# 诊断版 Git 读取
# =============================
def git_show_file_debug(commit_id: str, file_path: str) -> bytes:
    try:
        # 核心修复点：有时候 JSON 里的路径带了多余的仓库名，需要去掉
        # 比如：iverilog/netlist.cc -> netlist.cc
        # 如果你的文件读取不到，尝试取消下面这行的注释
        # file_path = file_path.split('/')[-1] 

        cmd = ["git", "show", f"{commit_id}:{file_path}"]
        result = subprocess.run(cmd, capture_output=True, cwd=GIT_REPO)
        
        if result.returncode != 0:
            # 打印错误信息，看看 Git 到底在抱怨什么
            error_msg = result.stderr.decode('utf-8', errors='ignore')
            print(f"❌ Git 错误: {file_path} @ {commit_id[:7]} -> {error_msg.strip()}")
            return b""
        
        return result.stdout
    except Exception as e:
        print(f"⚠️ 系统异常: {e}")
        return b""

# =============================
# 优化的特征提取
# =============================
def extract_features(source_bytes: bytes):
    if not source_bytes or len(source_bytes) < 10:
        return {k: 0 for k in RULES.keys()}

    tree = parser.parse(source_bytes)
    root = tree.root_node
    counts = {k: 0 for k in RULES.keys()}

    # 扩大匹配范围到所有 identifier 和 type 相关的节点
    def traverse(node):
        # 只要是包含文本的叶子节点都检查
        if not node.children:
            try:
                text = source_bytes[node.start_byte:node.end_byte].decode("utf-8", errors="ignore")
                if text:
                    for k, pattern in RULES.items():
                        if pattern.search(text):
                            counts[k] += 1
            except:
                pass
        for child in node.children:
            traverse(child)

    traverse(root)
    return counts

# =============================
# 诊断版主流程
# =============================
def process_debug(split: str):
    in_json = f"data_Verilator/{split}_fullrepo_candidates.json"
    out_csv = f"data_Verilator/{split}_ast_features_debug.csv"

    if not os.path.exists(in_json): return

    with open(in_json, "r") as f:
        dataset = json.load(f)

    rows = []
    # 只测试前 5 个 Bug，防止刷屏
    test_count = 0 

    for bug_id, bug_data in dataset.items():
        commit_id = str(bug_data.get("commit_id", ""))
        candidates = bug_data.get("candidates", [])[:10] # 每个 Bug 只测前 10 个候选文件

        for cand in candidates:
            file_name = cand.get("file_name", "")
            content = git_show_file_debug(commit_id, file_name)
            
            if content:
                feat = extract_features(content)
                # 打印第一个成功的例子
                if any(feat.values()) and test_count < 3:
                    print(f"✅ 成功! {file_name} 提取到特征: {feat}")
                    test_count += 1
            else:
                feat = {k: 0 for k in RULES.keys()}

            row = {"bug_id": bug_id, "file": file_name, **feat}
            rows.append(row)

    df = pd.DataFrame(rows)
    print(f"\n📊 诊断结束。前几行结果:\n{df.head()}")

if __name__ == "__main__":
    process_debug("test") # 先跑 test 集测试
'''