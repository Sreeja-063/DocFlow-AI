import sys
from pathlib import Path

# Add project root to Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.sqlite.session import SessionLocal
from app.db.sqlite.models import Document, Section, Version
from app.services.test_case_generator import generate_test_cases
from app.services.staleness_engine import update_staleness_for_document
from app.db.mongo.connection import mongo_db

def main():
    # 1. Connect to MongoDB
    print("🔌 Connecting to MongoDB...")
    mongo_db.connect()
    print("✅ MongoDB connected")

    db = SessionLocal()
    try:
        # 2. Get the document
        doc = db.query(Document).filter(Document.name == "CT-200 Manual").first()
        if not doc:
            print("❌ Document 'CT-200 Manual' not found. Run ingestion first.")
            return

        # 3. Get version 1
        version = db.query(Version).filter(
            Version.document_id == doc.id,
            Version.version_number == 1
        ).first()
        if not version:
            print("❌ Version 1 not found. Run extract_raw_text.py first.")
            return

        # 4. Use sections that exist in BOTH versions (from the query we ran earlier)
        # These section IDs exist in version 1 and have matches in version 2
        common_section_ids = [5, 9, 14, 10, 20, 23, 28, 30]
        
        sections = db.query(Section).filter(
            Section.id.in_(common_section_ids),
            Section.version_id == version.id
        ).limit(3).all()

        if not sections:
            print("❌ No sections found with the given IDs.")
            return

        print(f"\n📄 Generating test cases for {len(sections)} sections that exist in BOTH versions:")
        for s in sections:
            print(f"  - {s.heading} (ID: {s.id})")

        # 5. Generate test cases
        print("\n🤖 Generating test cases via Groq...")
        results = generate_test_cases([s.id for s in sections], doc.id, version.version_number)
        print(f"✅ Generated {len(results)} test cases and stored in MongoDB.")

        # 6. Check staleness against version 2
        version2 = db.query(Version).filter(
            Version.document_id == doc.id,
            Version.version_number == 2
        ).first()
        if version2:
            print("\n🔄 Checking staleness against version 2...")
            update_staleness_for_document(doc.id, 2)
            print("✅ Staleness check completed.")
        else:
            print("\nℹ️ Version 2 not found. Run ingest_version2.py first.")

        # 7. Retrieve and display test cases from MongoDB
        mongo = mongo_db.get_db()
        all_cases = list(mongo.test_cases.find({}, {"_id": 0}))
        print(f"\n📋 Total test cases in MongoDB: {len(all_cases)}")
        
        # Show staleness summary
        status_counts = {}
        for case in all_cases:
            status = case.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
        
        print("\n📊 Staleness Summary:")
        for status, count in status_counts.items():
            print(f"  - {status}: {count}")
        
        # Show first 5 test cases
        print("\n📝 Sample test cases:")
        for case in all_cases[:5]:
            status = case.get("status", "unknown")
            title = case.get("title", "Untitled")
            print(f"  - {title[:50]}... | Status: {status}")

        if len(all_cases) > 5:
            print(f"  ... and {len(all_cases) - 5} more.")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    main()