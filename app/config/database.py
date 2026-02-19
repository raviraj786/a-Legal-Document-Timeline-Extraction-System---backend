

from fastapi import FastAPI
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from app.models.user_model import User
from app.models.document_model import DocumentModel
from app.models.timeline_model import TimelineModel

client = AsyncIOMotorClient("mongodb+srv://raviraj:ravi1234@cluster0.hd87s2j.mongodb.net/case_timeline?appName=Cluster0")

db = client["legal_ai"]


async def init_db():

    await init_beanie(
        database=db,
        document_models=[User ,DocumentModel  , TimelineModel ]
    )

print("Beanie initialized")

