from beanie import Document, Indexed
from datetime import datetime
from typing import List, Optional

class TimelineModel(Document):
    document_id: Indexed(str) # Links to DocumentModel
    supabase_id: Indexed(str) # Links to User
    
    # AI Extracted Data
    date: str # Extracted date (e.g., "2024-05-12")
    title: str # Event heading
    description: str # Full detail of what happened
    
    # Legal Importance level
    significance: str = "Medium" # High, Medium, Low
    
    # List of people or organizations involved
    involved_parties: List[str] = []
    
    # Reference for legal citation (e.g., Page 4, Para 2)
    source_reference: Optional[str] = None 
    
    created_at: datetime = datetime.utcnow()

    class Settings:
        name = "timelines"