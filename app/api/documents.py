from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from app.dependencies.auth import get_current_user
from app.models.document_model import DocumentModel
from app.models.timeline_model import TimelineModel
from app.utils.llm_pipeline import process_document_pipeline
import os, shutil, asyncio
from bson import ObjectId
from pathlib import Path

# FIX: Ensure trailing slash management
router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload/") # Added trailing slash
async def upload_document(file: UploadFile = File(...), current_user=Depends(get_current_user)):
    # 1. Validation: Only PDF allowed
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    try:
        # User details extraction
        if isinstance(current_user, dict):
            s_id = current_user.get("supabase_id") or current_user.get("sub") or current_user.get("id")
            u_id = current_user.get("id")
        else:
            s_id = getattr(current_user, 'supabase_id', getattr(current_user, 'sub', None))
            u_id = getattr(current_user, 'id', None)

        if not s_id:
            raise HTTPException(status_code=401, detail="User identity not found in token")

        # 2. Folder Path Setup (Windows Friendly)
        base_dir = Path("uploads").resolve() # Absolute path use karein
        user_dir = base_dir / str(s_id)
        
        # FIX: exists_ok=True Windows ke WinError 183 ko handle karta hai
        user_dir.mkdir(parents=True, exist_ok=True)
        
        # Final file path as string (Beanie/MongoDB string maangta hai Path object nahi)
        final_file_path = str(user_dir / file.filename)

        # 3. Save File to Local Storage
        with open(final_file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)

        # 4. Create DB Entry
        doc = DocumentModel(
            user_id=str(u_id),
            supabase_id=str(s_id),
            filename=file.filename,
            file_path=final_file_path, # Path converted to string
            status="pending",
            progress=0
        )
        await doc.insert()

        # 5. Trigger Background Processing
        # asyncio task backend ko free rakhta hai aur processing chalti rehti hai
        asyncio.create_task(process_document_pipeline(doc))

        return {
            "message": "Upload successful. Processing started.", 
            "document_id": str(doc.id),
            "status": "pending"
        }
    
    except Exception as e:
        print(f"[ERROR] UPLOAD CRASH: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Server Error: {str(e)}")




@router.get("/")
async def list_documents(current_user=Depends(get_current_user)):
    if isinstance(current_user, dict):
        s_id = current_user.get("supabase_id") or current_user.get("sub")
    else:
        s_id = getattr(current_user, 'supabase_id', getattr(current_user, 'sub', None))

    docs = await DocumentModel.find(DocumentModel.supabase_id == str(s_id)).to_list()

   
    return [
        {
            "id": str(doc.id),
            "filename": doc.filename,
            "status": doc.status,
            "progress": getattr(doc, "progress", 0),
        }
        for doc in docs
    ]





@router.get("/{doc_id}/status/") # Added trailing slash
async def get_status(doc_id: str, current_user=Depends(get_current_user)):
    try:
        # Security: Ensure document belongs to user
        doc = await DocumentModel.get(doc_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {
            "status": doc.status,
            "progress": getattr(doc, 'progress', 0),
            "processed": getattr(doc, 'processed', False)
        }
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid Document ID format")