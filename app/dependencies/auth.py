from fastapi import Header, HTTPException
from app.utils.supabase_auth import verify_supabase_token
from app.models.user_model import User


async def get_current_user(authorization: str = Header(None)):

    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization missing")

    token = authorization.replace("Bearer ", "")

    user_data = await verify_supabase_token(token)

    supabase_id = user_data["id"]

    user = await User.find_one(User.supabase_id == supabase_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user
