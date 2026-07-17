import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from app.db.sqlite.session import SessionLocal
from app.db.sqlite.models import Document, Version, Section
from app.services.version_manager.matcher import match_sections, compare_hashes
from sqlalchemy.orm import joinedload

def get_version_sections(version_id: int, db):
    """Fetch all sections for a version as a flat list with metadata."""
    sections = db.query(Section).filter(Section.version_id == version_id).all()
    # Convert to dict
    return [{
        "id": s.id,
        "heading": s.heading,
        "body_text": s.body_text,
        "content_hash": s.content_hash,
        "level": s.level,
        "parent_id": s.parent_id,
        "order_index": s.order_index
    } for s in sections]

if __name__ == "__main__":
    db = SessionLocal()
    try:
        # Get document and versions
        doc = db.query(Document).filter(Document.name == "CT-200 Manual").first()
        if not doc:
            print("Document not found. Run ingest_version1.py first.")
            sys.exit(1)
        
        versions = {v.version_number: v for v in doc.versions}
        if 1 not in versions or 2 not in versions:
            print("Both versions 1 and 2 must exist. Run ingest_version2.py.")
            sys.exit(1)
        
        v1_id = versions[1].id
        v2_id = versions[2].id
        
        print(f"Comparing Version {v1_id} (v1) vs Version {v2_id} (v2)")
        print("=" * 50)
        
        # Fetch sections
        v1_sections = get_version_sections(v1_id, db)
        v2_sections = get_version_sections(v2_id, db)
        
        print(f"Version 1 sections: {len(v1_sections)}")
        print(f"Version 2 sections: {len(v2_sections)}")
        
        # Match sections
        matches = match_sections(v1_sections, v2_sections)
        
        # Analyze matches
        matched = [m for m in matches if m["status"] == "matched"]
        orphaned = [m for m in matches if m["status"] == "orphaned"]
        new = [m for m in matches if m["status"] == "new"]
        
        print(f"\nMatches: {len(matched)}")
        print(f"Orphaned (only in v1): {len(orphaned)}")
        print(f"New (only in v2): {len(new)}")
        
        # For matched sections, check if hash changed
        changed = []
        for m in matched:
            # Find the actual section objects
            v1_sec = next(s for s in v1_sections if s["id"] == m["v1_id"])
            v2_sec = next(s for s in v2_sections if s["id"] == m["v2_id"])
            if compare_hashes(v1_sec, v2_sec):
                changed.append({
                    "heading": v1_sec["heading"],
                    "v1_hash": v1_sec["content_hash"],
                    "v2_hash": v2_sec["content_hash"]
                })
        
        print(f"Changed content: {len(changed)}")
        
        if changed:
            print("\n--- Changed Sections ---")
            for c in changed[:5]:
                print(f"  {c['heading'][:60]}...")
                print(f"    v1 hash: {c['v1_hash']}")
                print(f"    v2 hash: {c['v2_hash']}")
        
    finally:
        db.close()