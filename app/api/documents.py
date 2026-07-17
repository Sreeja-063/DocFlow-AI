from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
import shutil
from pathlib import Path
from app.core.config import settings
from app.services.parser.pdf_parser import extract_blocks_with_metadata
from app.services.hierarchy_builder.builder import build_hierarchy
from app.services.hierarchy_builder.persist import save_hierarchy_to_db
from app.db.sqlite.session import get_db, init_db
from app.db.sqlite.models import Document

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are allowed")
    
    # Save file locally
    file_path = settings.UPLOAD_DIR / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # 1. Extract blocks
        blocks = extract_blocks_with_metadata(file_path)
        if not blocks:
            raise HTTPException(400, "No text found in PDF. Is it scanned?")
        
        # 2. Build hierarchy
        tree = build_hierarchy(blocks)
        if not tree:
            raise HTTPException(400, "Could not build hierarchy from document")
        
        # 3. Determine version number
        document_name = "CT-200 Manual"  # or extract from filename
        doc = db.query(Document).filter(Document.name == document_name).first()
        if doc:
            # New version
            latest_version = max([v.version_number for v in doc.versions], default=0)
            version_number = latest_version + 1
        else:
            version_number = 1
        
        # 4. Save to database
        version_id = save_hierarchy_to_db(
            db=db,
            document_name=document_name,
            version_number=version_number,
            tree=tree,
            file_path=str(file_path)
        )
        
        return {
            "status": "success",
            "document_name": document_name,
            "version_number": version_number,
            "version_id": version_id,
            "total_sections": len(tree)
        }
    except Exception as e:
        raise HTTPException(500, f"Parsing failed: {str(e)}")