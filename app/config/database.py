

import os
from dotenv import load_dotenv
from fastapi import FastAPI
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from app.models.user_model import User
from app.models.document_model import DocumentModel
from app.models.timeline_model import TimelineModel

load_dotenv()
import os
import logging
from dotenv import load_dotenv
from fastapi import FastAPI
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from app.models.user_model import User
from app.models.document_model import DocumentModel
from app.models.timeline_model import TimelineModel

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    raise ValueError("MONGODB_URI not found in environment variables. Database connection aborted.")

# Added serverSelectionTimeoutMS and tlsAllowInvalidCertificates for robust connection on Windows
client = AsyncIOMotorClient(
    MONGODB_URI, 
    serverSelectionTimeoutMS=10000,
    tlsAllowInvalidCertificates=True
)

db = client["legal_ai"]


async def init_db():
    try:
        logging.info("Starting Beanie initialization...")
        await init_beanie(
            database=db,
            document_models=[User, DocumentModel, TimelineModel]
        )
        logging.info("Beanie initialization completed.")
    except Exception as e:
        logging.error(f"Beanie initialization failed: {e}")
        raise e

logging.debug("Database module loaded.")
