import re
from typing import List, Dict

def clean_text(text: str) -> str:
    """
    清洗单段文本：
    - 去掉多余的空行
    - 去掉多余的空格和制表符
    - 去掉重复的页眉页脚（简单方法：去掉太短的行）
    - 保留中英文、数字、常见标点
    """
    # 按行处理
    lines = text.split("\n")
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        # 跳过空行
        if not line:
            continue
        # 跳过太短的行（可能是页眉页码）
        if len(line) < 5 and not any(c.isalpha() for c in line):
            continue
        # 压缩多余空格
        line = re.sub(r"\s+", " ", line)
        cleaned_lines.append(line)
    
    return "\n".join(cleaned_lines)

def clean_pages(pages: List[Dict]) -> List[Dict]:
    """
    对解析后的每一页执行清洗
    """
    cleaned = []
    for page in pages:
        cleaned_text = clean_text(page["text"])
        cleaned.append({
            "page_num": page["page_num"],
            "text": cleaned_text,
            "file_name": page["file_name"]
        })
    return cleaned

if __name__ == "__main__":
    import json, os
    
    # 测试：清洗 data/processed 下的第一个 JSON
    processed_dir = "data/processed"
    json_files = [f for f in os.listdir(processed_dir) if f.endswith(".json")]
    
    if not json_files:
        print("❌ 请先运行 pdf_parser.py 生成解析结果")
    else:
        input_path = os.path.join(processed_dir, json_files[0])
        with open(input_path, "r", encoding="utf-8") as f:
            pages = json.load(f)
        
        print(f"清洗前：{len(pages)} 页")
        cleaned_pages = clean_pages(pages)
        
        # 保存清洗结果（覆盖原文件或另存）
        output_path = input_path.replace(".json", "_cleaned.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(cleaned_pages, f, ensure_ascii=False, indent=2)
        print(f"清洗后：{len(cleaned_pages)} 页，已保存到 {output_path}")
        
        # 打印第一页前 200 字作为预览
        if cleaned_pages:
            preview = cleaned_pages[0]["text"][:200]
            print(f"\n第一页预览：\n{preview}...")