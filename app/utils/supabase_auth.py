import httpx
from fastapi import HTTPException
import os
from dotenv import load_dotenv


load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "../../.env"))




SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip().replace('"', '')
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "").strip().replace('"', '')




async def verify_supabase_token(token: str):

    clean_token = token.strip().replace('"', '')
    
    print(f"DEBUG: Clean Token: {clean_token[:20]}...")

    try:

        async with httpx.AsyncClient() as client:

            response = await client.get(
                f"{SUPABASE_URL}/auth/v1/user",
                headers={
                    "Authorization": f"Bearer {token}",
                    "apikey": SUPABASE_ANON_KEY,   # ✅ REQUIRED
                }
            )

        # print("Supabase body:", response.text)

        if response.status_code != 200:

            raise HTTPException(
                status_code=401,
                detail="Invalid Supabase token"
            )

        return response.json()

    except Exception as e:

        print("VERIFY ERROR:", e)

        raise HTTPException(
            status_code=401,
            detail="Token verification failed"
        )
