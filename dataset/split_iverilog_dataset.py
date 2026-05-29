import pandas as pd
from sklearn.model_selection import train_test_split

# 读取 Excel
df = pd.read_csv(r"E:\Averilog\code\data\Iverilog_Bug_organized.csv")

# 去掉 header 行数检查
print("总样本数：", len(df))

# 先拆出训练集（70%），剩余30%再拆验证和测试
train_df, temp_df = train_test_split(df, test_size=0.3, random_state=42, shuffle=True)
val_df, test_df = train_test_split(temp_df, test_size=0.5, random_state=42, shuffle=True)

# 保存
train_df.to_csv(r"E:\Averilog\BugFileBR\iverilog_train.csv", index=False)
val_df.to_csv(r"E:\Averilog\BugFileBR\iverilog_val.csv", index=False)
test_df.to_csv(r"E:\Averilog\BugFileBR\iverilog_test.csv", index=False)

print(f"训练集: {len(train_df)}，验证集: {len(val_df)}，测试集: {len(test_df)}")


