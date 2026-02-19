from beanie import Document, Indexed
from datetime import datetime
from typing import Optional

class DocumentModel(Document):
    user_id: str  # MongoDB ID of the user
    supabase_id: Indexed(str) # For easier filtering
    filename: str
    file_path: str
    file_size: Optional[int] = 0 # In bytes
    
    # Status handling for Frontend UI (Spinners/Progress bars)
    status: str = "pending" # pending, processing, completed, failed
    
    # Progress tracking (0-100) for real-time UI
    progress: int = 0 
    
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

    class Settings:
        name = "documents"