import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from app.core.config import settings
from app.services.parser.pdf_parser import extract_raw_text, extract_blocks_with_metadata
from app.services.hierarchy_builder.builder import build_hierarchy
from app.db.sqlite.session import init_db, SessionLocal
from app.services.hierarchy_builder.persist import save_hierarchy_to_db

if __name__ == "__main__":
    pdf_path = settings.DATA_DIR / "ct200_manual.pdf"
    
    if not pdf_path.exists():
        print(f"ERROR: PDF not found at {pdf_path}")
        print("Please place ct200_manual.pdf in the 'data/' folder.")
        sys.exit(1)
    
    print(f"Extracting from: {pdf_path.name}")
    print("=" * 50)
    
    # 1. Raw text preview
    raw = extract_raw_text(pdf_path)
    print("\n--- RAW TEXT (First 1000 chars) ---")
    print(raw[:1000])
    if len(raw) > 1000:
        print("\n... (truncated) ...")
    
    # 2. Extract blocks with metadata
    print("\n\n--- BLOCKS WITH METADATA (First 5) ---")
    blocks = extract_blocks_with_metadata(pdf_path)
    
    if not blocks:
        print("Warning: No blocks found. Is this a scanned PDF?")
    else:
        for i, block in enumerate(blocks[:5]):
            print(f"Block {i+1}: Page={block['page']}, Font={block['font_size']}, Y={block['y_position']}, Text='{block['text'][:40]}...'")
    
    # 3. Build hierarchy
    print("\n\n--- BUILDING HIERARCHY ---")
    tree = build_hierarchy(blocks)
    
    def print_tree(nodes, indent=0, max_depth=3):
        if indent >= max_depth:
            return
        for node in nodes:
            print("  " * indent + f"├─ [{node['level']}] {node['heading'][:50]}...")
            if node.get("body_text"):
                preview = node["body_text"][:60].replace("\n", " ")
                print("  " * (indent + 1) + f"└─ {preview}...")
            print_tree(node.get("children", []), indent + 1, max_depth)
    
    print_tree(tree)
    print(f"\nTotal top-level sections: {len(tree)}")
    
    # 4. Persist to SQLite
    print("\n\n--- SAVING TO DATABASE ---")
    init_db()
    db = SessionLocal()
    try:
        version_id = save_hierarchy_to_db(
            db=db,
            document_name="CT-200 Manual",
            version_number=1,
            tree=tree,
            file_path=str(pdf_path)
        )
        print(f"✅ Saved to database! Version ID: {version_id}")
    except Exception as e:
        print(f"❌ Error saving: {e}")
    finally:
        db.close()
    
    print("=" * 50)
    print(f"Total blocks extracted: {len(blocks)}")