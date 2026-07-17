import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.llm.client import groq_client
from app.db.sqlite.session import SessionLocal
from app.db.sqlite.models import Section

def test_groq():
    print("🔍 Testing Groq API...")
    
    # Get a real section from the database
    db = SessionLocal()
    try:
        section = db.query(Section).filter(Section.heading.like("3.2%")).first()
        if not section:
            print("❌ No section found. Run the ingestion scripts first.")
            return
        
        print(f"📄 Using section: {section.heading}")
        print(f"📝 Body text: {section.body_text[:200]}...")
        
        # Build a prompt
        prompt = f"""
        You are a QA engineer for a medical device company.
        
        Based on the following document section, generate 3 specific, testable QA test cases.
        Each test case must have:
        - "title": A short name
        - "preconditions": What needs to be set up before the test
        - "steps": List of actions to perform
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
        Section content: {section.body_text}
        """
        
        print("\n🤖 Sending to Groq...")
        result = groq_client.generate_json(prompt)
        
        print("\n✅ Received response:")
        print(json.dumps(result, indent=2))
        
    finally:
        db.close()

if __name__ == "__main__":
    import json
    test_groq()