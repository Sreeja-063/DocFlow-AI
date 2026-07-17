'''from sqlalchemy.orm import Session
from app.db.sqlite.session import get_db as sqlite_get_db
from app.db.mongo.database import get_mongo_client


def get_db() -> Session:
    """
    FastAPI dependency that provides a SQLite database session.
    Usage: db: Session = Depends(get_db)
    """
    db = sqlite_get_db()
    try:
        yield db
    finally:
        db.close()


def get_mongo():
    """
    FastAPI dependency that provides a MongoDB database instance.
    Usage: mongo_db = Depends(get_mongo)
    """
    client = get_mongo_client()
    try:
        yield client["docflow_ai"]
    finally:
        client.close()
        '''