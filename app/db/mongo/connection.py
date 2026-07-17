from pymongo import MongoClient
from app.core.config import settings

class MongoDB:
    client: MongoClient = None
    db = None

    def connect(self):
        if not settings.MONGO_URI:
            raise ValueError("MONGO_URI is not set in .env file")
        
        self.client = MongoClient(settings.MONGO_URI)
        self.db = self.client[settings.MONGO_DB_NAME]
        
        # Create indexes for performance
        self.db.test_cases.create_index([("section_id", 1), ("version_generated_from", 1)])
        self.db.test_cases.create_index("source_hash")
        self.db.test_cases.create_index("document_id")
        print(f"✅ Connected to MongoDB: {settings.MONGO_DB_NAME}")
        return self.db

    def get_db(self):
        if self.db is None:
            self.connect()
        return self.db

# Singleton instance
mongo_db = MongoDB()