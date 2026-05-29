import pandas as pd
import os

# ============================
# 路径配置
# ============================


TRAIN_CSV = r"Verilator_train_fullrepo_candidates_bge.csv"
VAL_CSV = r"Verilator_val_fullrepo_candidates_bge.csv"
TEST_CSV = r"Verilator_test_fullrepo_candidates_bge.csv"
BUG_FEATURE_CSV = r"Verilator_bug_root_features.csv"
TRAIN_FILE_FEATURE_CSV = r"Verilator_train_fullrepo_file_ast_stage_features.csv"
VAL_FILE_FEATURE_CSV   = r"Verilator_val_fullrepo_file_ast_stage_features.csv"
TEST_FILE_FEATURE_CSV = r"Verilator_test_fullrepo_file_ast_stage_features.csv"
OUT_TRAIN = r"Verilator_train_fullrepo_structured.csv"
OUT_VAL   = r"Verilator_val_fullrepo_structured.csv"
OUT_TEST  = r"Verilator_test_fullrepo_structured.csv"
# ============================
# 统一构建函数
# ============================

def build_dataset(base_csv, file_feature_csv, output_csv):

    print(f"\n====== 处理 {base_csv} ======")

    # 1️⃣ 读取基础训练数据
    base_df = pd.read_csv(base_csv)

    # 2️⃣ 读取 Bug 特征
    bug_df = pd.read_csv(BUG_FEATURE_CSV)
    bug_df = bug_df.rename(columns={"issue_id": "bug_id"})

    # 3️⃣ 读取 File 特征
    file_df = pd.read_csv(file_feature_csv)

    # 只保留需要的列
    file_df = file_df[[
        "bug_id",
        "file_name",
        "expr_density",
        "netlist_density",
        "width_density",
        "elab_density",
        "backend_density",
        "parser_density"
    ]]

    # ============================
    # 4️⃣ merge Bug 特征
    # ============================

    df = base_df.merge(
        bug_df,
        on="bug_id",
        how="left"
    )

    # ============================
    # 5️⃣ merge File 特征
    # ============================

    df = df.merge(
        file_df,
        on=["bug_id", "file_name"],
        how="left"
    )

    # 缺失填0
    df.fillna(0, inplace=True)

    # ============================
    # 6️⃣ 构建 6 个交叉特征
    # ============================

    df["match_expression"] = df["expression_error"] * df["expr_density"]
    df["match_width"]      = df["width_signed_error"] * df["width_density"]
    df["match_scope"]      = df["scope_error"] * df["elab_density"]
    df["match_type"]       = df["type_error"] * df["netlist_density"]
    df["match_port"]       = df["port_error"] * df["netlist_density"]
    df["match_cond"]       = df["conditional_error"] * df["expr_density"]

    # ============================
    # 保存
    # ============================

    df.to_csv(output_csv, index=False, encoding="utf-8-sig")

    print(f"✅ 已保存: {output_csv}")
    print("最终特征列数:", len(df.columns))


# ============================
# 主流程
# ============================

if __name__ == "__main__":

    build_dataset(
        TRAIN_CSV,
        TRAIN_FILE_FEATURE_CSV,
        OUT_TRAIN
    )

    build_dataset(
        VAL_CSV,
        VAL_FILE_FEATURE_CSV,
        OUT_VAL
    )
    build_dataset(
        TEST_CSV,
        TEST_FILE_FEATURE_CSV,
        OUT_TEST
    )