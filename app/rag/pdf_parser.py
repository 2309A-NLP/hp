import fitz  # PyMuPDF 的导入名
import os
import json
from typing import List, Dict

def parse_pdf(pdf_path: str) -> List[Dict]:
    """
    解析单个 PDF 文件，返回一个列表
    列表中每个元素是一个字典，包含：
    - page_num: 页码
    - text: 该页的纯文本
    - file_name: 文件名
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF 文件不存在: {pdf_path}")
    
    file_name = os.path.basename(pdf_path)
    doc = fitz.open(pdf_path)
    pages = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        pages.append({
            "page_num": page_num + 1,  # 页码从 1 开始
            "text": text,
            "file_name": file_name
        })
    
    doc.close()
    return pages

def save_parsed_result(pages: List[Dict], output_path: str):
    """将解析结果保存为 JSON 文件"""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(pages, f, ensure_ascii=False, indent=2)
    print(f"✅ 解析结果已保存到 {output_path}")

if __name__ == "__main__":
    # 测试：解析 data/raw 下的第一个 PDF
    raw_dir = "data/raw"
    pdf_files = [f for f in os.listdir(raw_dir) if f.endswith(".pdf")]
    
    if not pdf_files:
        print("❌ 请先在 data/raw 文件夹里放一个 PDF 文件")
    else:
        pdf_path = os.path.join(raw_dir, pdf_files[0])
        print(f"正在解析: {pdf_path}")
        pages = parse_pdf(pdf_path)
        print(f"共解析出 {len(pages)} 页")
        
        # 保存到 data/processed/
        output_path = f"data/processed/{pdf_files[0].replace('.pdf', '')}.json"
        save_parsed_result(pages, output_path)