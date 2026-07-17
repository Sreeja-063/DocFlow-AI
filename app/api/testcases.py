from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from bson import ObjectId
from app.db.sqlite.session import get_db
from app.db.sqlite.models import Section, Version
from app.services.test_case_generator import generate_test_cases
from app.services.staleness_engine import update_staleness_for_document
from app.db.mongo.connection import mongo_db

router = APIRouter(prefix="/testcases", tags=["Test Cases"])

class GenerateRequest(BaseModel):
    document_id: int
    version_number: int
    section_ids: List[int]

@router.post("/generate")
def generate(req: GenerateRequest, db: Session = Depends(get_db)):
    # Verify sections exist in that version
    sections = db.query(Section).filter(
        Section.id.in_(req.section_ids),
        Section.version_id == req.version_number
    ).count()
    if sections != len(req.section_ids):
        raise HTTPException(400, "Some section IDs don't exist in this version")
    
    results = generate_test_cases(req.section_ids, req.document_id, req.version_number)
    return {"generated": len(results), "test_cases": results}

@router.get("/")
def list_test_cases(
    document_id: Optional[int] = Query(None),
    section_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None)
):
    mongo = mongo_db.get_db()
    query = {}
    if document_id:
        query["document_id"] = document_id
    if section_id:
        query["section_id"] = section_id
    if status:
        query["status"] = status
    
    cases = list(mongo.test_cases.find(query, {"_id": 0}))
    return cases

@router.get("/{test_case_id}")
def get_test_case(test_case_id: str):
    try:
        obj_id = ObjectId(test_case_id)
    except:
        raise HTTPException(400, "Invalid test case ID")
    
    mongo = mongo_db.get_db()
    case = mongo.test_cases.find_one({"_id": obj_id}, {"_id": 0})
    if not case:
        raise HTTPException(404, "Test case not found")
    return case

@router.post("/staleness/check/{document_id}/{version_number}")
def trigger_staleness_check(document_id: int, version_number: int):
    update_staleness_for_document(document_id, version_number)
    return {"status": "staleness updated"}