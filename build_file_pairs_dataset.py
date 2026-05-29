import pandas as pd
import os
import json
import glob

def build_file_pairs_dataset():
    """构建文件对形式的数据集"""
    
    print("=== 构建文件对形式的数据集 ===")
    
    # 1. 读取整理后的数据集
    organized_data = pd.read_csv(r"E:\Averilog\code\data\Iverilog_Bug_organized.csv")
    print(f"读取到 {len(organized_data)} 条bug记录")
    
    # 2. 读取源代码文件列表
    source_dir = r"E:\Averilog\iverilog_cpp_files"
    source_files = get_source_files(source_dir)
    print(f"找到 {len(source_files)} 个源代码文件")
    
    # 3. 构建文件对数据集
    file_pairs = []
    
    for _, bug_row in organized_data.iterrows():
        bug_id = str(bug_row['issue_id'])
        files_str = str(bug_row['files'])
        message = str(bug_row['message'])
        
        # 解析真实错误文件
        true_files = parse_files(files_str)
        
        # 为每个bug创建与所有源代码文件的配对
        for source_file in source_files:
            # 计算相对路径（用于匹配）
            rel_path = os.path.relpath(source_file, source_dir)
            
            # 判断是否为真实错误文件
            is_true_file = is_matching_file(rel_path, true_files)
            
            # 获取文件修改次数（需要你提供Git数据）
            modification_count = get_modification_count(bug_id, rel_path)
            
            file_pair = {
                'bug_id': bug_id,
                'file_path': source_file,
                'file_name': rel_path,
                'is_true_file': is_true_file,
                'modification_count': modification_count,
                'message': message,
                'true_files': ';'.join(true_files)
            }
            
            file_pairs.append(file_pair)
    
    # 4. 转换为DataFrame
    df = pd.DataFrame(file_pairs)
    
    # 5. 保存数据集
    output_file = r"E:\Averilog\code\data\file_pairs_dataset.csv"
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"\n=== 数据集构建完成 ===")
    print(f"总文件对数: {len(df)}")
    print(f"Bug数量: {df['bug_id'].nunique()}")
    print(f"文件数量: {df['file_name'].nunique()}")
    print(f"正样本数: {df['is_true_file'].sum()}")
    print(f"负样本数: {(~df['is_true_file']).sum()}")
    print(f"输出文件: {output_file}")
    
    # 6. 显示统计信息
    print(f"\n=== 统计信息 ===")
    print(f"每个bug平均文件对数: {len(df) / df['bug_id'].nunique():.1f}")
    print(f"正样本比例: {df['is_true_file'].mean()*100:.2f}%")
    
    # 显示一些示例
    print(f"\n=== 数据示例 ===")
    print("前5个文件对:")
    for i, row in df.head().iterrows():
        label = "✓" if row['is_true_file'] else "✗"
        print(f"  {label} Bug {row['bug_id']} -> {row['file_name']} (修改次数: {row['modification_count']})")
    
    return df

def get_source_files(source_dir):
    """获取所有源代码文件"""
    exts = [".c", ".cc", ".cpp"]
    files = []
    
    for ext in exts:
        pattern = os.path.join(source_dir, f"**/*{ext}")
        files.extend(glob.glob(pattern, recursive=True))
    
    return files

def parse_files(files_str):
    """解析文件字符串"""
    if pd.isna(files_str) or files_str == 'nan':
        return []
    
    # 支持分号和逗号分隔
    files = []
    for part in str(files_str).split(';'):
        files.extend(part.split(','))
    
    # 清理空格并标准化路径分隔符
    files = [f.strip().replace('/', '\\') for f in files if f.strip()]
    return files

def is_matching_file(file_path, true_files):
    """判断文件是否匹配真实错误文件"""
    if not true_files:
        return False
    
    # 标准化路径
    file_path = file_path.replace('/', '\\')
    
    for true_file in true_files:
        true_file = true_file.replace('/', '\\')
        
        # 多种匹配方式
        if (file_path == true_file or
            file_path.endswith(true_file) or
            true_file in file_path or
            os.path.basename(file_path) == os.path.basename(true_file)):
            return True
    
    return False

def get_modification_count(bug_id, file_path):
    """获取文件修改次数（需要你提供Git数据）"""
    # TODO: 这里需要你提供Git数据
    # 可能的实现方式：
    # 1. 从你之前提取的Git数据中读取
    # 2. 或者重新运行Git命令
    
    # 临时返回0，需要你提供实际数据
    return 0

if __name__ == "__main__":
    build_file_pairs_dataset()
