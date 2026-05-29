import os
import json
import re
import openai 
import time
from typing import Dict, Any, List, Tuple, Optional
import traceback
from openai import APIError 
OPENAI_API_KEY = "sk-Hl73Kyz0QODH4oVX9966E3E7BbB04f649cC94d7696F8C12b"
openai.api_key = OPENAI_API_KEY
openai.base_url = "https://api.gpt.ge/v1/"
openai.default_headers = {"x-foo": "true"}
MODEL_NAME = "gpt-5"

#
#MODEL_NAME = "GPT-5-Chat" 
#API_KEY = "Bearer sk-KxmofmJntv5bUGsvaE75ijCkcc2TCv6Nk4sBdkl2poMt1ALg"
#BASE_URL = "https://api.deepbricks.ai/v1/"
#client = openai.OpenAI(api_key=API_KEY, base_url=BASE_URL)

BASE_DIR = r"/media/oscar6/6F682A90B86D8F9F1/wkb/code/dataset/Verilator_bug_reports"
OUTPUT_DIR = "/media/oscar6/6F682A90B86D8F9F1/wkb/code/dataset/Verilator_structured_bug_reports"
os.makedirs(OUTPUT_DIR, exist_ok=True)


INITIAL_DELAY = 1
MAX_VERILOG_RETRIES = 3


def build_initial_prompt(issue_data: Dict[str, Any]) -> str:
    issue_data_str = json.dumps(issue_data, indent=2, ensure_ascii=False)
    return f""" 
You are a senior engineer familiar with Verilog compiler implementations (e.g., Icarus Verilog or Verilator), and have strong C/C++ systems programming knowledge.

Your task is to read and understand the provided GitHub bug report (JSON format) from the Icarus Verilog project and convert it into a structured summary suitable for static bug localization feature generation.

The original Bug Report data is provided below:
---
{issue_data_str}
---

Please perform an in-depth analysis and output the following fields using Markdown Level 3 Headings (###). The content within each field must be clean and ready for machine parsing.

### Summary
Rephrase the original title into a clear, concise full sentence, describing the core nature of the bug (e.g., crash, parser error, incorrect simulation behavior).

### Description
Analyze the body content and summarize the technical issue in natural language, including:
1.  **Observed Behavior**: What is the error, crash, or incorrect result?
2.  **Verilog Feature**: Which specific Verilog construct, syntax, or language feature is involved?
3.  **Phase Analysis**: **MUST explicitly state** which compilation/simulation phase the bug most likely occurs in (Parsing, Elaboration, RTL Optimization, VVP Runtime Execution).
4.  You do not need to include reproduction steps.

### Testcase (Verilog)
**!!! CRITICAL: MUST OUTPUT A SINGLE, CLEAN VERILOG CODE BLOCK IMMEDIATELY BELOW THIS LINE. !!!**
**(CRITICAL FEATURE)** Extract or synthesize the **minimal, unique Verilog testcase** that precisely captures the semantic structure or trigger that causes this bug.
-   The output **must** be contained within a single ````verilog` code block.
-   Do NOT add surrounding text or explanation within this block.
-   **Example Format:**
```verilog
module top;
    // Your minimal test logic here
endmodule
```
-   **DO NOT OMIT THE CODE BLOCK.**

### Affected_Files (C/C++)
Only extract C/C++ source files that are **explicitly mentioned** in the body (e.g., from an error message or stack trace).
-   The output **must** be a clean Python list of strings (e.g., `["file1.cc", "file2.cpp"]`).
-   Do NOT add surrounding text, quotes, or markdown formatting around the list.
-   If no C/C++ files are mentioned, return an empty list: `[]`
"""

def build_correction_prompt(issue_data: Dict[str, Any], failed_code: str, error_feedback: str, previous_markdown: str) -> str:
    return f"""
You previously generated the following full structured Markdown (for context). DO NOT change the non-Verilog parts.
--- PREVIOUS STRUCTURED OUTPUT START ---
{previous_markdown}
--- PREVIOUS STRUCTURED OUTPUT END ---

Only the Verilog testcase in the "### Testcase (Verilog)" section is incorrect. Your job:
1) Keep **exactly** the Summary, Description, and Affected_Files sections unchanged.
2) Replace ONLY the content inside the triple-backticked verilog block under "### Testcase (Verilog)" with corrected Verilog.
3) The corrected Verilog MUST be a complete minimal test module that preserves the original bug-triggering logic.
4) Ensure the module has a top-level module name (e.g., module issue_{issue_data.get('issue_id', 'X')}_tb; ... endmodule) and balanced begin/end.
5) Do NOT add prose or comments outside the structured Markdown. Output the full structured Markdown (with three backticks around verilog).
--- FAILED CODE (for reference) ---
```verilog
{failed_code}
--- STRUCTURE CHECK NOTE ---
{error_feedback}
"""


def save_raw_markdown(bug_id: str, attempt: int, markdown_text: str, debug_dir: str):
    os.makedirs(debug_dir, exist_ok=True)
    path = os.path.join(debug_dir, f"{bug_id}_attempt{attempt}_raw.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(markdown_text)


def parse_markdown_sections(markdown_text: str) -> Dict[str, Any]:
    sections = {
        "Summary": "",
        "Description": "",
        "Testcase (Verilog)": "",
        "Affected_Files (C/C++)": []
    }

    markdown_text = markdown_text.replace('\r\n', '\n').strip()

    pattern = r'(?m)^###\s+(Summary|Description|Testcase\s*\(Verilog\)|Affected_Files\s*\(C/C\+\+\))\s*$'
    parts = re.split(pattern, markdown_text)

    for i in range(1, len(parts), 2):
        header = parts[i].strip()
        content = parts[i + 1].strip()

        if re.fullmatch(r"Testcase\s*\(Verilog\)", header, re.IGNORECASE):
            # 优先匹配带代码块的
            m = re.search(r"```verilog\s*\n([\s\S]*?)```", content, re.IGNORECASE)
            if m:
                code = m.group(1).strip()
            else:
                # 备用：接受无代码块的原始内容
                code = content.strip() 
            sections["Testcase (Verilog)"] = code

        elif re.fullmatch(r"Affected_Files\s*\(C/C\+\+\)", header, re.IGNORECASE):
            try:
                # 尝试解析纯 Python 列表
                arr = json.loads(content)
                if isinstance(arr, list):
                    sections["Affected_Files (C/C++)"] = arr
                else:
                    sections["Affected_Files (C/C++)"] = []
            except Exception:
                # 备用：从文本中提取文件路径
                files = re.findall(r"[\w./-]+?\.(?:c|cc|cpp|h|y|l)", content)
                sections["Affected_Files (C/C++)"] = files

        elif header.lower() == "summary":
            sections["Summary"] = content.strip()

        elif header.lower() == "description":
            sections["Description"] = content.strip()

    return sections


def auto_wrap_and_fix(verilog_code: str, bug_id: str) -> Tuple[str, List[str]]:
    """
    修正后的包裹/平衡函数：
    - 关键修正：只有在 Verilog 代码中完全**缺失 'module' 关键字时**才进行包裹。
    - 尝试平衡 begin/end（仅作为启发式修正）。
    """
    notes = []
    code = verilog_code or ""
    lower = code.lower()

    # 1. 检查是否需要包裹
    # 如果代码中包含 'module' 关键字，则认为它已经是完整的模块结构，跳过外部包裹。
    if not re.search(r'\bmodule\b', lower):
        wrapper_start = f"module issue_{bug_id}_tb;\n// autogenerated wrapper BEGIN\n"
        wrapper_end = "\n// autogenerated wrapper END\nendmodule\n"
        code = wrapper_start + code + wrapper_end
        notes.append(f"auto-wrapped with module issue_{bug_id}_tb (was missing 'module')")
        lower = code.lower() # 更新 lower

    # 2. 尝试平衡 begin/end (启发式修正)
    bcount = lower.count("begin")
    ecount = lower.count("end")
    endmodule_count = lower.count("endmodule")
    
    # 排除 endmodule 后的净 'end' 数量
    net_end_count = ecount - endmodule_count

    if bcount > net_end_count:
        # 如果 begin 远多于净 end，尝试在末尾追加 end
        diff = bcount - net_end_count
        if diff > 0 and diff < 5: # 只对小幅度的不平衡进行修正
            # 找到最后一个 endmodule 之前的换行符进行插入，如果没有则直接追加
            if re.search(r'endmodule\s*$', code.strip(), re.IGNORECASE):
                # 如果代码以 endmodule 结束，在它之前插入缺失的 end
                code = code.rsplit('endmodule', 1)[0] + ("\nend" * diff) + "\nendmodule"
            else:
                # 否则在末尾追加 (这种情况不应发生在已包裹的代码中)
                code += ("\nend" * diff)
                
            notes.append(f"appended {diff} 'end' to balance inner blocks")
    
    # 3. 移除可能的空行和多余空格
    code = code.strip()

    return code, notes

def verify_verilog_syntax(verilog_code: str, bug_id: str) -> Tuple[bool, str, str]:
    """
    改进版结构验证函数：仅检查最小结构合理性（module/endmodule数量、begin/end近似平衡）
    采用宽容度来处理 Verilog/SystemVerilog 结构。
    """
    if not verilog_code or not verilog_code.strip():
        return False, "Verilog code is empty.", ""

    # 使用修正后的 auto_wrap_and_fix，它不会错误地包裹多模块代码
    fixed_code, notes = auto_wrap_and_fix(verilog_code, bug_id)

    # --- 1. Module/Endmodule 检查 (容忍度为 1) ---
    # 允许最多 1 个的差异，这主要用于处理 GPT 潜在的微小错误
    modules = len(re.findall(r'\bmodule\b', fixed_code, re.IGNORECASE))
    endmods = len(re.findall(r'\bendmodule\b', fixed_code, re.IGNORECASE))
    
    if modules == 0 or endmods == 0 or abs(modules - endmods) > 1:
        return False, f"Module/Endmodule count mismatch ({modules}/{endmods}).", fixed_code

    # --- 2. begin/end 容忍性检查 (容忍度为 3) ---
    # 简单计数，但允许较大误差以适应注释、字符串和复杂的块结构
    begin_count = fixed_code.lower().count("begin")
    end_count = fixed_code.lower().count("end")
    
    if abs(begin_count - end_count) > 3:
        return False, f"Begin/End imbalance ({begin_count} vs {end_count}).", fixed_code

    # --- 3. 判断结果 ---
    msg = "Structural validation passed"
    if notes:
        msg += f" (fixes: {'; '.join(notes)})"
    else:
        msg += " without modification."

    return True, msg, fixed_code


def process_bug_reports():
    files_to_process = [f for f in os.listdir(BASE_DIR) if f.endswith('.json') and f.startswith('bug_report_')]
    total_files = len(files_to_process)
    print(f"📂 在 {BASE_DIR} 发现 {total_files} 个 Bug 报告文件。")
    print(f"📌 当前使用的 Deepbricks 模型: {MODEL_NAME}")

    success_log_path = os.path.join(OUTPUT_DIR, "success_cases.log")
    fail_log_path = os.path.join(OUTPUT_DIR, "fail_cases.log")

    try:
        with open(success_log_path, "a", encoding="utf-8") as success_log, \
                open(fail_log_path, "a", encoding="utf-8") as fail_log:

            for i, file_name in enumerate(files_to_process):
                bug_id_match = re.search(r"bug_report_(\d+)\.json", file_name)
                if not bug_id_match:
                    continue
                bug_id = bug_id_match.group(1)
                bug_file_path = os.path.join(BASE_DIR, file_name)
                output_file_name = f"bug_report_{bug_id}.formatted.json"
                output_file_path = os.path.join(OUTPUT_DIR, output_file_name)

                if os.path.exists(output_file_path):
                    print(f"[{i + 1}/{total_files} - 跳过] 已存在: {output_file_name}")
                    continue

                try:
                    with open(bug_file_path, "r", encoding="utf-8") as f:
                        issue_data = json.load(f)
                except Exception as e:
                    print(f"[错误] JSON 解析失败: {file_name} - {e}")
                    continue

                structured = None
                is_valid = False
                fixed_code = ""
                api_prompt = build_initial_prompt(issue_data)
                markdown_result = ""

                for attempt in range(MAX_VERILOG_RETRIES + 1):
                    current_delay = INITIAL_DELAY
                    # API Retry Loop (inner loop)
                    for api_retry in range(5):
                        try:
                            print(
                                f"[{i + 1}/{total_files}] Bug #{bug_id} (尝试 {attempt}) - API 调用 {api_retry + 1}...")
                            
                            response =  openai.chat.completions.create(
                                model=MODEL_NAME,
                                messages=[
                                    {"role": "system",
                                     "content": "You are a senior engineer who excels at analyzing bug reports and extracting minimal, structured code and information."},
                                    {"role": "user", "content": api_prompt}
                                ]
#                                temperature=0.2,
#                                max_tokens=3000
                            )
                            print("________________")
                            print(response)
                            print("************")
                            # 调试点 1: 检查响应内容
                            markdown_result = response.choices[0].message.content
                            
                            if not markdown_result:
                                print("🚨 致命警告：API 调用成功但返回内容为空 (response.choices[0].message.content is None/Empty)!")
                                # 尝试记录空结果并退出 API 循环
                                save_raw_markdown(bug_id, attempt, "EMPTY RESPONSE BODY", os.path.join(OUTPUT_DIR, "debug"))
                                structured = None
                                break # 退出 API 重试循环，进入下一个尝试（如果还有）
                            
                            print(f"    [API 成功] 响应长度: {len(markdown_result)} 字符.")
                            save_raw_markdown(bug_id, attempt, markdown_result, os.path.join(OUTPUT_DIR, "debug"))
                            structured = parse_markdown_sections(markdown_result)
                            break  # Exit API retry loop
                            
                        except APIError as e: # 修正：正确捕获 APIError
                            print(f"    [API 错误] 调用失败: {e}. 正在重试...")
                            time.sleep(current_delay)
                            current_delay *= 2
                        except Exception as e:
                            print(f"    [致命错误] API 期间发生意外错误: {e}")
                            traceback.print_exc()
                            structured = None
                            break  # Exit API retry loop

                    if not structured:
                        # 如果 API 调用连续失败或返回空内容，我们继续到下一个 bug 报告
                        break  
                        
                    # 调试点 2: 检查解析出的 Verilog 代码
                    verilog_code = structured.get("Testcase (Verilog)", "")
                    if not verilog_code.strip():
                        is_valid = False
                        verilog_error = "GPT returned an empty or improperly formatted Verilog block (after parsing)."
                        print(f"    [解析失败] {verilog_error}")
                    else:
                        # 调用结构化验证函数
                        is_valid, verilog_error, fixed_code = verify_verilog_syntax(verilog_code, bug_id)
                        
                    structured['last_verilog_error'] = verilog_error

                    if is_valid:
                        print(f"    [验证成功] Verilog 结构检查通过。")
                        break  

                    if attempt < MAX_VERILOG_RETRIES:
                        print(f"    [验证失败] Verilog 结构错误。准备发送反馈进行纠正...")
                        # 确保发送给 LLM 的反馈 prompt 使用了最新的 fixed_code
                        api_prompt = build_correction_prompt(issue_data, fixed_code, verilog_error, markdown_result)
                    else:
                        print(f"    [失败] 达到最大纠正次数 ({MAX_VERILOG_RETRIES})，放弃纠正。")

                if structured:
                    structured['testcase_valid'] = is_valid
                    
                    # 总是使用修正或验证后的代码作为最终输出
                    final_code = fixed_code if fixed_code.strip() else structured["Testcase (Verilog)"]
                    structured["Testcase (Verilog)"] = final_code
                    
                    if is_valid:
                        success_log.write(f"#{bug_id}\n")
                        print(f"[{i + 1}/{total_files} - Log] 记录成功案例 #{bug_id}")
                    else:
                        verilog_error_summary = structured.get('last_verilog_error', 'Unknown Error')
                        fail_log.write(f"#{bug_id} | {verilog_error_summary.splitlines()[0][:100]}...\n")
                        print(f"[{i + 1}/{total_files} - Log] 记录失败案例 #{bug_id}")

                    try:
                        with open(output_file_path, "w", encoding="utf-8") as out_f:
                            json.dump(structured, out_f, ensure_ascii=False, indent=2)
                        print(f"[{i + 1}/{total_files} - 保存] 结构化结果已保存：{output_file_name}")
                    except Exception as e:
                        print(f"[错误] 保存文件失败: {output_file_path} - {e}")

    except Exception as e:
        print(f"\n[严重错误] 主处理循环或日志文件操作失败: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    process_bug_reports()
