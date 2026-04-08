from fastapi import APIRouter, HTTPException, Header , Depends
from app.models.user_model import User
from app.utils.supabase_auth import verify_supabase_token
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/sync-user")
async def sync_user(
    authorization: str = Header(None)
):

    try:

        print("User model fields:", User.model_fields)

        if not authorization:
            raise HTTPException(
                status_code=401,
                detail="Authorization missing"
            )

        token = authorization.replace("Bearer ", "")

        user_data = await verify_supabase_token(token)

        print("supabase_id:", user_data["id"])
        # print("full user_data:", user_data)

        supabase_id = user_data["id"]
        email = user_data["email"]

        
        print("supabase_id:", supabase_id)


        existing_user = await User.find_one(
            User.supabase_id == supabase_id
        )

        if not existing_user:
            # Check by email too - case insensitive
            existing_user = await User.find_one(
                User.email == email.lower()
            )
            
            if existing_user:
                # Update supabase_id if it changed
                existing_user.supabase_id = supabase_id
                await existing_user.save()
                return {
                    "message": "User ID updated",
                    "user": existing_user
                }

        if existing_user:
            return {
                "message": "User exists",
                "user": existing_user
            }

        # Create New User
        new_user = User(
            supabase_id=supabase_id,
            email=email.lower()
        )

        await new_user.insert()

        return {
            "message": "User created",
            "user": new_user
        }

    except Exception as e:

        print("ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )




@router.get("/me")
async def get_me(current_user=Depends(get_current_user)):
    return {
        "email": current_user.email,
        "supabase_id": current_user.supabase_id,
        "id": str(current_user.id)
    }