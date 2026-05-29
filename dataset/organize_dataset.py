#整理数据集：复制Excel文件，修改files格式，更新message内容 从"E:\Averilog\BugFileBR\Iverilog—Bug.csv.xlsx"保存到 "E:\Averilog\code\data\Iverilog_Bug_organized.xlsx" 
# 从bug_report_xxx.json文件中读取title和body
#结果：csv文件
#列名	含义	示例
#issue_id	Bug报告编号	"756", "632", "298"
#files	文件路径	"E:\Averilog\iverilog_cpp_files\elaborate.cc"
#message	Bug报告内容	"Bug报告内容"
#message	Bug报告内容	"Bug报告内容"
import pandas as pd
import json
import os
import shutil

def organize_dataset():
    """整理数据集：复制Excel文件，修改files格式，更新message内容"""
    
    # 源文件和目标文件路径
    source_excel = r"E:\Averilog\BugFileBR\Iverilog—Bug.csv.xlsx"
    target_excel = r"E:\Averilog\code\data\Iverilog_Bug_organized.xlsx"
    bug_reports_dir = r"E:\Averilog\BugFileBR\BugFileBR\iverlog_bug_reports"
    
    print("=== 开始整理数据集 ===")
    
    # 1. 读取原始Excel文件
    print("正在读取原始Excel文件...")
    try:
        df = pd.read_excel(source_excel)
        print(f"成功读取 {len(df)} 条记录")
        print(f"列名: {list(df.columns)}")
    except Exception as e:
        print(f"读取Excel文件失败: {e}")
        return
    
    # 2. 修改files列：将斜杠改为反斜杠
    print("正在修改files列格式...")
    if 'files' in df.columns:
        df['files'] = df['files'].astype(str).str.replace('/', '\\')
        print("files列格式已更新")
    else:
        print("警告: 未找到files列")
    
    # 3. 更新message列：从JSON文件读取title和body
    print("正在更新message列...")
    updated_messages = []
    missing_bugs = []
    
    for i, row in df.iterrows():
        issue_id = str(row['issue_id'])
        bug_json_path = os.path.join(bug_reports_dir, issue_id, f"bug_report_{issue_id}.json")
        
        if os.path.exists(bug_json_path):
            try:
                with open(bug_json_path, 'r', encoding='utf-8') as f:
                    bug_data = json.load(f)
                    title = bug_data.get('title', '')
                    body = bug_data.get('body', '')
                    # 合并title和body
                    message = f"{title} {body}".strip()
                    updated_messages.append(message)
            except Exception as e:
                print(f"读取bug报告 {issue_id} 失败: {e}")
                updated_messages.append(row.get('message', ''))
        else:
            print(f"Bug报告文件不存在: {bug_json_path}")
            missing_bugs.append(issue_id)
            updated_messages.append(row.get('message', ''))
    
    # 更新message列
    df['message'] = updated_messages
    
    print(f"成功更新 {len(updated_messages)} 条message记录")
    if missing_bugs:
        print(f"缺失的bug报告: {missing_bugs}")
    
    # 4. 显示数据预览
    print("\n数据预览:")
    print(f"总记录数: {len(df)}")
    print(f"列名: {list(df.columns)}")
    
    # 显示前几行数据
    print("\n前5行数据:")
    for i, row in df.head().iterrows():
        print(f"  {i+1}. Issue {row['issue_id']}: {row['files'][:50]}...")
        print(f"     Message: {row['message'][:100]}...")
    
    # 5. 清理message列中的特殊字符
    print("正在清理message列中的特殊字符...")
    df['message'] = df['message'].astype(str).str.replace('\n', ' ').str.replace('\r', ' ').str.replace('\t', ' ')
    
    # 6. 保存为CSV格式（避免Excel编码问题）
    csv_path = target_excel.replace('.xlsx', '.csv')
    print(f"\n正在保存到: {csv_path}")
    try:
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print("数据集整理完成！")
        
        # 7. 尝试保存Excel格式（如果失败就跳过）
        try:
            df.to_excel(target_excel, index=False)
            print(f"同时保存为Excel格式: {target_excel}")
        except Exception as excel_e:
            print(f"Excel保存失败（跳过）: {excel_e}")
        
    except Exception as e:
        print(f"保存CSV文件失败: {e}")
        return
    
    # 8. 统计信息
    print(f"\n=== 整理完成统计 ===")
    print(f"原始记录数: {len(df)}")
    print(f"成功更新message的记录数: {len([m for m in updated_messages if m.strip()])}")
    print(f"缺失bug报告数: {len(missing_bugs)}")
    print(f"CSV文件: {csv_path}")
    
    return df

if __name__ == "__main__":
    organize_dataset()
