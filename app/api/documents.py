from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
import shutil
from app.core.config import settings
from app.services.parser.pdf_parser import extract_raw_text, extract_blocks_with_metadata

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    # 1. Validate file type
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # 2. Save file locally
    file_path = settings.UPLOAD_DIR / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 3. Test extraction (Stage 1: Just get raw text to prove it works)
    try:
        raw_text = extract_raw_text(file_path)
        blocks = extract_blocks_with_metadata(file_path)
        
        # Return success with a snippet for the user to see
        return {
            "filename": file.filename,
            "status": "uploaded_and_parsed",
            "total_characters": len(raw_text),
            "total_blocks_found": len(blocks),
            "preview": raw_text[:500] + "..." if len(raw_text) > 500 else raw_text,
            "first_few_blocks": blocks[:5]  # Show the first 5 lines with metadata
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Parsing failed: {str(e)}")