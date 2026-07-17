import fitz
from pathlib import Path
from typing import List, Dict, Any

def extract_raw_text(file_path: Path) -> str:
    doc = fitz.open(file_path)
    full_text = ""
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        full_text += page.get_text()
    doc.close()
    return full_text

def extract_blocks_with_metadata(file_path: Path) -> List[Dict[str, Any]]:
    doc = fitz.open(file_path)
    blocks = []
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        raw_dict = page.get_text("dict")
        
        for block in raw_dict.get("blocks", []):
            if "lines" in block:
                for line in block["lines"]:
                    line_text = ""
                    line_font_sizes = []
                    for span in line["spans"]:
                        line_text += span["text"]
                        line_font_sizes.append(span["size"])
                    
                    if line_text.strip():
                        avg_font_size = sum(line_font_sizes) / len(line_font_sizes) if line_font_sizes else 0
                        blocks.append({
                            "page": page_num + 1,
                            "text": line_text.strip(),
                            "font_size": round(avg_font_size, 2),
                            "y_position": round(line["bbox"][1], 2),
                            "x_position": round(line["bbox"][0], 2)
                        })
    doc.close()
    return blocks