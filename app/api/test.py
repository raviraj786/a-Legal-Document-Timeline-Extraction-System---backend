# app/routers/auth.py (ya jahan bhi aapka router hai)
from fastapi import APIRouter, Depends
from app.dependencies.auth import get_current_user
from app.models.user_model import User

# Prefix badal kar "/auth" kar diya
router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "supabase_id": current_user.supabase_id
    }