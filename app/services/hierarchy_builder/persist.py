from sqlalchemy.orm import Session
from app.db.sqlite.models import Document, Version, Section
from typing import List, Dict, Any
from datetime import datetime

def save_hierarchy_to_db(
    db: Session,
    document_name: str,
    version_number: int,
    tree: List[Dict[str, Any]],
    file_path: str = None
) -> int:
    document = db.query(Document).filter(Document.name == document_name).first()
    if not document:
        document = Document(name=document_name)
        db.add(document)
        db.flush()
    
    version = Version(
        document_id=document.id,
        version_number=version_number,
        file_path=file_path,
        uploaded_at=datetime.utcnow()
    )
    db.add(version)
    db.flush()
    
    def insert_node(node: Dict[str, Any], parent_id: int = None, order: int = 0):
        section = Section(
            version_id=version.id,
            parent_id=parent_id,
            heading=node["heading"],
            level=node["level"],
            body_text=node.get("body_text", ""),
            content_hash=node.get("content_hash", ""),
            page=node.get("page"),
            font_size=node.get("font_size"),
            y_position=node.get("y_position"),
            order_index=order
        )
        db.add(section)
        db.flush()
        for idx, child in enumerate(node.get("children", [])):
            insert_node(child, parent_id=section.id, order=idx)
    
    for idx, root_node in enumerate(tree):
        insert_node(root_node, parent_id=None, order=idx)
    
    total = db.query(Section).filter(Section.version_id == version.id).count()
    version.total_sections = total
    db.commit()
    return version.id