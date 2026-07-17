import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from app.core.config import settings
from app.services.parser.pdf_parser import extract_blocks_with_metadata
from app.services.hierarchy_builder.builder import build_hierarchy
from app.db.sqlite.session import SessionLocal
from app.services.hierarchy_builder.persist import save_hierarchy_to_db

if __name__ == "__main__":
    pdf_path = settings.DATA_DIR / "ct200_manual_v2.pdf"
    
    if not pdf_path.exists():
        print(f"ERROR: PDF not found at {pdf_path}")
        print("Please place ct200_manual_v2.pdf in the 'data/' folder.")
        sys.exit(1)
    
    print(f"Extracting from: {pdf_path.name}")
    print("=" * 50)
    
    # Extract blocks
    blocks = extract_blocks_with_metadata(pdf_path)
    print(f"Extracted {len(blocks)} blocks")
    
    # Build hierarchy
    tree = build_hierarchy(blocks)
    print(f"Built tree with {len(tree)} top-level sections")
    
    # Save as version 2
    db = SessionLocal()
    try:
        version_id = save_hierarchy_to_db(
            db=db,
            document_name="CT-200 Manual",
            version_number=2,
            tree=tree,
            file_path=str(pdf_path)
        )
        print(f"✅ Saved version 2! Version ID: {version_id}")
    except Exception as e:
        print(f"❌ Error saving: {e}")
    finally:
        db.close()