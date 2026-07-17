from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from app.db.sqlite.session import get_db
from app.db.sqlite.models import Selection, SelectionSection, Section, Version

router = APIRouter(prefix="/selections", tags=["Selections"])

class CreateSelectionRequest(BaseModel):
    name: str
    document_id: int
    version_number: int
    section_ids: List[int]

@router.post("/")
def create_selection(req: CreateSelectionRequest, db: Session = Depends(get_db)):
    # Verify version exists
    version = db.query(Version).filter(
        Version.document_id == req.document_id,
        Version.version_number == req.version_number
    ).first()
    if not version:
        raise HTTPException(404, f"Version {req.version_number} not found")
    
    # Verify all sections exist in this version
    sections = db.query(Section).filter(
        Section.id.in_(req.section_ids),
        Section.version_id == version.id
    ).count()
    if sections != len(req.section_ids):
        raise HTTPException(400, "Some section IDs don't exist in this version")
    
    # Create selection
    selection = Selection(
        name=req.name,
        document_id=req.document_id,
        version_id=version.id
    )
    db.add(selection)
    db.flush()
    
    # Link sections
    for sec_id in req.section_ids:
        link = SelectionSection(selection_id=selection.id, section_id=sec_id)
        db.add(link)
    
    db.commit()
    return {"id": selection.id, "name": selection.name}

@router.get("/")
def list_selections(db: Session = Depends(get_db)):
    return db.query(Selection).all()

@router.get("/{selection_id}")
def get_selection(selection_id: int, db: Session = Depends(get_db)):
    selection = db.query(Selection).filter(Selection.id == selection_id).first()
    if not selection:
        raise HTTPException(404, "Selection not found")
    # Load section IDs
    section_ids = [link.section_id for link in selection.section_links]
    return {
        "id": selection.id,
        "name": selection.name,
        "document_id": selection.document_id,
        "version_id": selection.version_id,
        "section_ids": section_ids
    }