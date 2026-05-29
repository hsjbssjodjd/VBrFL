#在iverilog项目文件找到所有.c,.cc,.cpp文件，并复制到iverilog_cpp_files文件夹中，作为候选数据集
import os
import shutil
from pathlib import Path

# 源目录
SOURCE_DIR = r"E:\Averilog\BugFileBR\BugFileBR\iverilog"

# 目标目录（在当前工作区创建）
TARGET_DIR = r"E:\Averilog\iverilog_cpp_files"

# 要复制的文件扩展名
EXTENSIONS = [".c", ".cc", ".cpp"]

def copy_cpp_files():
    """复制指定扩展名的文件到新文件夹"""
    
    # 创建目标目录
    os.makedirs(TARGET_DIR, exist_ok=True)
    print(f"目标目录已创建: {TARGET_DIR}")
    
    # 检查源目录是否存在
    if not os.path.exists(SOURCE_DIR):
        print(f"错误: 源目录不存在 - {SOURCE_DIR}")
        return
    
    copied_count = 0
    total_size = 0
    
    # 遍历源目录及其子目录
    for root, dirs, files in os.walk(SOURCE_DIR):
        for file in files:
            # 检查文件扩展名
            if any(file.lower().endswith(ext) for ext in EXTENSIONS):
                source_path = os.path.join(root, file)
                
                # 保持相对路径结构
                rel_path = os.path.relpath(source_path, SOURCE_DIR)
                target_path = os.path.join(TARGET_DIR, rel_path)
                
                # 创建目标子目录
                target_subdir = os.path.dirname(target_path)
                os.makedirs(target_subdir, exist_ok=True)
                
                try:
                    # 复制文件
                    shutil.copy2(source_path, target_path)
                    file_size = os.path.getsize(source_path)
                    total_size += file_size
                    copied_count += 1
                    print(f"已复制: {rel_path} ({file_size} bytes)")
                    
                except Exception as e:
                    print(f"复制失败: {rel_path} - {str(e)}")
    
    print(f"\n复制完成!")
    print(f"总共复制了 {copied_count} 个文件")
    print(f"总大小: {total_size / 1024 / 1024:.2f} MB")
    print(f"文件保存在: {TARGET_DIR}")

if __name__ == "__main__":
    copy_cpp_files()