from fastapi import FastAPI
from app.core.config import settings
import app.api.documents as documents  # <-- CHANGED TO ABSOLUTE IMPORT

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION
)

# Include Routers
app.include_router(documents.router)

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.APP_NAME}", "version": settings.APP_VERSION}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "data_dir": str(settings.DATA_DIR)}