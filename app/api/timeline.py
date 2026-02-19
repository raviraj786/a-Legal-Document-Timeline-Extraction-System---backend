from fastapi import APIRouter, Depends, HTTPException
from app.dependencies.auth import get_current_user
from app.models.timeline_model import TimelineModel
from typing import List

router = APIRouter(prefix="/timeline", tags=["Timeline"])

@router.get("/{document_id}/")
async def get_timeline(document_id: str, current_user=Depends(get_current_user)):
    try:
        events = await TimelineModel.find({
            "document_id": document_id,
            "supabase_id": current_user.supabase_id
        }).sort("date").to_list()

        if not events:
            return []

        return [
            {
                "id": str(event.id),
                "date": event.date,
                "description": event.description,
                "involved_parties": event.involved_parties,
                "significance": event.significance,
            }
            for event in events
        ]

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))