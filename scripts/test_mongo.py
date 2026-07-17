import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.mongo.connection import mongo_db

if __name__ == "__main__":
    print("🔍 Testing MongoDB connection...")
    try:
        db = mongo_db.connect()
        # List collections to verify
        collections = db.list_collection_names()
        print(f"✅ Connected! Collections: {collections}")
        print(f"   Database: {db.name}")
    except Exception as e:
        print(f"❌ Connection failed: {e}")