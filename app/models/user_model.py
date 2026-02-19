from beanie import Document, Indexed
from datetime import datetime
from typing import Optional

class User(Document):
    # Supabase ID is unique and indexed for fast lookups
    supabase_id: Indexed(str, unique=True)
    email: Indexed(str, unique=True)
    full_name: Optional[str] = None
    created_at: datetime = datetime.utcnow()
    last_login: datetime = datetime.utcnow()

    class Settings:
        name = "users" # MongoDB collection name