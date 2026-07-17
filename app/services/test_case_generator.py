from pydoc import doc

from pymongo import results

from app.services.llm.client import groq_client
from app.db.sqlite.session import SessionLocal
from app.db.sqlite.models import Section
from app.db.mongo.connection import mongo_db
from datetime import datetime
import json
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_test_cases(section_ids: list, document_id: int, version_number: int):
    """
    Generate test cases for a list of section IDs and store them in MongoDB.
    """
    db = SessionLocal()
    results = []
    
    try:
        for sec_id in section_ids:
            section = db.query(Section).filter(Section.id == sec_id).first()
            if not section:
                logger.warning(f"Section {sec_id} not found, skipping")
                continue
            
            # Build the prompt
            prompt = f"""
            You are a QA engineer for a medical device company.
            
            Based on the following document section, generate 3 specific, testable QA test cases.
            Each test case must have:
            - "title": A short name
            - "preconditions": What needs to be set up before the test
            - "steps": List of actions to perform (as strings)
            - "expected_result": What should happen
            
            Return ONLY valid JSON in this exact format:
            {{
              "test_cases": [
                {{
                  "title": "...",
                  "preconditions": "...",
                  "steps": ["step 1", "step 2"],
                  "expected_result": "..."
                }}
              ]
            }}
            
            Section heading: {section.heading}
            Section content: {section.body_text[:2000]}
            """
            
            raw_result = groq_client.generate_json(prompt)
            
            # Handle potential errors in LLM response
            if "error" in raw_result:
                logger.error(f"LLM error for section {sec_id}: {raw_result['error']}")
                continue
            
            # Store each test case separately
            test_case_list = raw_result.get("test_cases", [])
            if not test_case_list:
                logger.warning(f"No test cases generated for section {sec_id}")
                continue
                
            for tc in test_case_list:
                doc = {
                    "section_id": section.id,
                    "section_heading": section.heading,
                    "document_id": document_id,
                    "version_generated_from": version_number,
                    "source_hash": section.content_hash,
                    "title": tc.get("title", "Untitled"),
                    "preconditions": tc.get("preconditions", ""),
                    "steps": tc.get("steps", []),
                    "expected_result": tc.get("expected_result", ""),
                    "generated_at": datetime.utcnow().isoformat(),
                    "status": "valid"
                }
                insert_result = mongo_db.get_db().test_cases.insert_one(doc)
                doc["_id"] = str(insert_result.inserted_id)  # Convert ObjectId to string
                results.append(doc)
                logger.info(f"✅ Test case generated: {tc.get('title', 'Untitled')}")
    
    except Exception as e:
        logger.error(f"Error generating test cases: {e}")
    finally:
        db.close()
    
    return results