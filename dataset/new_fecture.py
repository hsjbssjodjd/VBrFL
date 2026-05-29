#提取新的stf特征
import os
import json
import re
import pandas as pd

# ========== STF 正则 ==========
RE_UNARY_OP = re.compile(r'[\s\(][\-!~]\s*\w')
RE_BINARY_OP = re.compile(r'\w\s*[\+\-\*/&\|\^]\s*\w')
RE_REDUCTION_OP = re.compile(r'[\&\|\^]\s*\(')
RE_BIT_SELECT = re.compile(r'\[\s*\d+\s*\]')
RE_PART_SELECT = re.compile(r'\[\s*\d+\s*:\s*\d+\s*\]')
RE_ZERO_WIDTH = re.compile(r'\[\s*0\s*:\s*0\s*\]')

# ========== STF 提取函数 ==========
def extract_stf_features(bug_json: dict) -> dict:
    text = (
        bug_json.get("title", "") + "\n" +
        bug_json.get("body", "") + "\n" +
        bug_json.get("Summary", "") + "\n" +
        bug_json.get("Description", "")
    ).lower()

    testcase = bug_json.get("Testcase (Verilog)", "").lower()

    features = {}

    # 表达式类
    features["stf_has_unary_op"] = int(bool(RE_UNARY_OP.search(testcase)))
    features["stf_has_binary_op"] = int(bool(RE_BINARY_OP.search(testcase)))
    features["stf_has_reduction_op"] = int(bool(RE_REDUCTION_OP.search(testcase)))
    features["stf_has_parentheses"] = int("(" in testcase and ")" in testcase)
    features["stf_has_nested_expr"] = int(
        testcase.count("(") >= 2 and testcase.count(")") >= 2
    )

    # 位宽 / 类型
    features["stf_has_bit_select"] = int(bool(RE_BIT_SELECT.search(testcase)))
    features["stf_has_part_select"] = int(bool(RE_PART_SELECT.search(testcase)))
    features["stf_has_zero_width"] = int(bool(RE_ZERO_WIDTH.search(testcase)))
    features["stf_has_signed"] = int("signed" in testcase)
    features["stf_has_unsigned"] = int("unsigned" in testcase)
    features["stf_has_cast"] = int("'(" in testcase)

    # 行为结构
    features["stf_has_assign"] = int("assign" in testcase)
    features["stf_has_always"] = int("always" in testcase)
    features["stf_has_always_comb"] = int("always_comb" in testcase)
    features["stf_has_always_ff"] = int("always_ff" in testcase)
    features["stf_has_initial"] = int("initial" in testcase)

    # 结构性构造
    features["stf_has_generate"] = int("generate" in testcase or "genvar" in testcase)
    features["stf_has_param"] = int("parameter" in testcase or "localparam" in testcase)
    features["stf_has_function"] = int("function" in testcase)
    features["stf_has_task"] = int("task" in testcase)

    # 复杂度
    features["stf_expr_op_count"] = sum(
        testcase.count(op) for op in ["+", "-", "*", "/", "&", "|", "^", "~"]
    )
    features["stf_testcase_lines"] = len(
        [l for l in testcase.splitlines() if l.strip()]
    )

    return features

def get_bug_id(bug: dict, fname: str) -> int:
    # 1. JSON 里如果明确给了（将来可能有）
    if "issue_id" in bug:
        return int(bug["issue_id"])
    if "bug_id" in bug:
        return int(bug["bug_id"])

    # 2. 否则从文件名中提取
    m = re.search(r'bug_report_(\d+)', fname)
    if not m:
        raise ValueError(f"Cannot extract bug_id from filename: {fname}")
    return int(m.group(1))


# ========== 主流程 ==========
def build_stf_excel(input_dir: str, output_excel: str):
    rows = []

    for fname in sorted(os.listdir(input_dir)):
        if not fname.endswith(".json"):
            continue

        fpath = os.path.join(input_dir, fname)
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                bug = json.load(f)
       
        except Exception as e:
            print(f"[SKIP] Failed to load {fname}: {e}")
            continue

        bug_id = get_bug_id(bug, fname)

        stf = extract_stf_features(bug)
        stf["bug_id"] = bug_id
        stf["json_file"] = fname

        rows.append(stf)

    df = pd.DataFrame(rows)
    df = df.sort_values("bug_id")
    assert df["bug_id"].apply(lambda x: isinstance(x, int)).all()

    df.to_csv(output_excel, index=False)
    print(f"[OK] STF features saved to: {output_excel}")
    print(f"[INFO] Total bugs processed: {len(df)}")


if __name__ == "__main__":
    INPUT_DIR = "/media/oscar6/6F682A90B86D8F9F1/wkb/code/dataset/structured_bug_reports"
    OUTPUT_EXCEL = "stf_features.csv"

    build_stf_excel(INPUT_DIR, OUTPUT_EXCEL)
