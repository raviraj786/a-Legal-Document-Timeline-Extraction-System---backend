import os
from dotenv import load_dotenv
from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

# Database and Models
from app.config.database import init_db

# Routers
from app.api.auth import router as auth_router
from app.api.documents import router as doc_router
from app.api.timeline import router as timeline_router

import logging

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

# Load environment variables
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Server start hone par ye function database connect karega 
    aur zaroori folders banayega.
    """
    # 1. Ensure uploads directory exists
    if not os.path.exists("uploads"):
        os.makedirs("uploads")
        logging.info("Created 'uploads' directory")

    # 2. Initialize Database (Beanie + MongoDB)
    try:
        await init_db()
        logging.info("MongoDB Connected & Models Initialized")
    except Exception as e:
        logging.error(f"Database connection failed: {e}")
        # Server stop na ho isliye handle kiya, par production me check karein
    
    yield
    logging.info("Shutdown complete")


app = FastAPI(
    title="LegalAI API",
    description="Backend for Legal Document Timeline Extraction",
    version="1.0.0",
    lifespan=lifespan
)

# --- CORS Configuration ---
# Iske bina Next.js (port 3000) backend (port 8000) ko call nahi kar payega
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://192.168.0.123:3000"
    
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"], # GET, POST, DELETE, etc.
    allow_headers=["*"], # Authorization headers, etc.
)

# --- Routes Registration ---
app.include_router(auth_router)
app.include_router(doc_router)
app.include_router(timeline_router)

# Basic Health Checks
@app.get("/", tags=["Health"])
async def root():
    return {
        "status": "Online",
        "message": "LegalAI Backend is running",
        "docs": "/docs"
    }

@app.get("/health", tags=["Health"])
async def health_check():
    return {"database": "connected", "server": "healthy"}

if __name__ == "__main__":
    import uvicorn
    # Server run karne ke liye: python app/main.py
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)