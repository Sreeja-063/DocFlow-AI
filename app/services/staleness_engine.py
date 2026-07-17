from app.db.mongo.connection import mongo_db
from app.db.sqlite.session import SessionLocal
from app.db.sqlite.models import Section, Version
from datetime import datetime

def update_staleness_for_document(document_id: int, new_version_number: int):
    """
    After a new version is ingested, recompute staleness for all test cases
    linked to that document.
    """
    db = SessionLocal()
    mongo = mongo_db.get_db()
    
    try:
        # Get the latest version of the document
        latest_version = db.query(Version).filter(
            Version.document_id == document_id,
            Version.version_number == new_version_number
        ).first()
        
        if not latest_version:
            print(f"⚠️ Version {new_version_number} not found for document {document_id}")
            return
        
        # Find all test cases for this document
        test_cases = list(mongo.test_cases.find({"document_id": document_id}))
        print(f"🔄 Checking {len(test_cases)} test cases for staleness...")
        
        stale_count = 0
        valid_count = 0
        orphaned_count = 0
        
        for tc in test_cases:
            section_id = tc["section_id"]
            source_hash = tc["source_hash"]
            
            # Find the section in the latest version
            latest_section = db.query(Section).filter(
                Section.id == section_id,
                Section.version_id == latest_version.id
            ).first()
            
            if not latest_section:
                # Section doesn't exist in latest version → orphaned
                mongo.test_cases.update_one(
                    {"_id": tc["_id"]},
                    {"$set": {
                        "status": "orphaned",
                        "staleness_checked_at": datetime.utcnow().isoformat()
                    }}
                )
                orphaned_count += 1
            else:
                # Compare hashes
                if latest_section.content_hash != source_hash:
                    # Content changed → stale
                    mongo.test_cases.update_one(
                        {"_id": tc["_id"]},
                        {"$set": {
                            "status": "stale",
                            "staleness_checked_at": datetime.utcnow().isoformat()
                        }}
                    )
                    stale_count += 1
                else:
                    # Content unchanged → still valid
                    mongo.test_cases.update_one(
                        {"_id": tc["_id"]},
                        {"$set": {
                            "status": "valid",
                            "staleness_checked_at": datetime.utcnow().isoformat()
                        }}
                    )
                    valid_count += 1
        
        print(f"✅ Staleness check complete: {valid_count} valid, {stale_count} stale, {orphaned_count} orphaned")
        
    except Exception as e:
        print(f"❌ Error in staleness check: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


def get_staleness_status(test_case_id: str) -> str:
    """
    Get the staleness status of a specific test case.
    """
    mongo = mongo_db.get_db()
    test_case = mongo.test_cases.find_one({"_id": test_case_id})
    if not test_case:
        return "not_found"
    return test_case.get("status", "unknown")


def get_test_cases_with_staleness(document_id: int = None, section_id: int = None):
    """
    Get all test cases with their current staleness status.
    """
    mongo = mongo_db.get_db()
    query = {}
    if document_id:
        query["document_id"] = document_id
    if section_id:
        query["section_id"] = section_id
    
    cases = list(mongo.test_cases.find(query, {"_id": 0}))
    return cases