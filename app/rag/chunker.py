import json
import os
from typing import List, Dict

def fixed_length_chunk(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    固定长度分块：每 chunk_size 个字切一刀，前后重叠 overlap 个字。
    这样切出来的卡片大小均匀，适合大多数场景。
    """
    chunks = []
    start = 0
    text_len = len(text)
    
    while start < text_len:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap  # 下一段要往回退 overlap 个字，保证不会把一句话切断
    
    return chunks

def paragraph_chunk(text: str) -> List[str]:
    """
    段落分块：按换行符切分，一个自然段就是一张卡片。
    适合法条、指南这类本身就有清晰段落结构的文本。
    """
    paragraphs = text.split("\n")
    chunks = [p.strip() for p in paragraphs if len(p.strip()) > 10]
    return chunks

def chunk_text(pages: List[Dict], method: str = "fixed", chunk_size: int = 500, overlap: int = 50) -> List[Dict]:
    """
    对多页文本进行分块，返回带标签的卡片列表。
    每张卡片包含：
    - chunk_id: 唯一编号
    - text: 卡片上的文字
    - file_name: 来源文件
    - page_num: 来源页码
    """
    all_chunks = []
    chunk_index = 0
    
    for page in pages:
        text = page["text"]
        if not text:
            continue
        
        # 根据方法选择分块方式
        if method == "paragraph":
            chunks = paragraph_chunk(text)
        else:
            chunks = fixed_length_chunk(text, chunk_size, overlap)
        
        # 给每张卡片贴标签
        for chunk in chunks:
            if len(chunk.strip()) < 10:  # 太短的卡片不要
                continue
            all_chunks.append({
                "chunk_id": chunk_index,
                "text": chunk.strip(),
                "file_name": page.get("file_name", ""),
                "page_num": page.get("page_num", 0)
            })
            chunk_index += 1
    
    return all_chunks

def save_chunks(chunks: List[Dict], output_path: str):
    """把卡片保存为 JSON 文件"""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    print(f"✅ 共生成 {len(chunks)} 张卡片，已保存到 {output_path}")

if __name__ == "__main__":
    # 测试：读取 data/processed/ 下的第一个 _cleaned.json 文件
    processed_dir = "data/processed"
    json_files = [f for f in os.listdir(processed_dir) if f.endswith("_cleaned.json")]
    
    if not json_files:
        print("❌ 请先运行 text_cleaner.py 生成清洗后的 JSON")
    else:
        input_path = os.path.join(processed_dir, json_files[0])
        
        with open(input_path, "r", encoding="utf-8") as f:
            pages = json.load(f)
        
        # 用段落分块（因为法条本身段落清晰）
        chunks = chunk_text(pages, method="paragraph")
        
        # 保存到 data/processed/ 下
        output_path = input_path.replace("_cleaned.json", "_chunks.json")
        save_chunks(chunks, output_path)
        
        # 打印前 3 张卡片预览
        print("\n📋 前 3 张卡片预览：")
        for i, chunk in enumerate(chunks[:3]):
            print(f"\n--- 卡片 {i}（页码 {chunk['page_num']}）---")
            print(chunk["text"][:150] + "..." if len(chunk["text"]) > 150 else chunk["text"])