import os
import json
import asyncio
from openai import OpenAI
from dotenv import load_dotenv
from app.models.timeline_model import TimelineModel
from app.models.document_model import DocumentModel # Add this for status updates


load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "../../.env"))


client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HUGGING_FACE_TOKEN"), 
)

async def extract_events_from_llm(chunk: str):
    prompt = f"""
    You are a legal document expert. Extract events in strict CHRONOLOGICAL order.
    For each event, provide:
    - date: (YYYY-MM-DD format if possible, else text)
    - title: (Short heading for the event)
    - description: (Detailed summary of what happened)
    - involved_parties: (List of names or organizations)
    - significance: (Why is this important for the case? High, Medium, or Low)

    Return ONLY a valid JSON object with the key "events". 
    Example: {{"events": [{{ "date": "...", "title": "...", "description": "...", "involved_parties": [], "significance": "..." }}]}}
    
    Text: {chunk}
    """

    try:
        response = client.chat.completions.create(
            model="Qwen/Qwen2.5-Coder-7B-Instruct", 
            messages=[{"role": "user", "content": prompt}],
            # FIX: Spelling was "jspn_object"
            response_format={"type": "json_object"},
            temperature=0.1
        )

        content = response.choices[0].message.content
        data = json.loads(content)
        # Ensure it always returns a list
        return data.get("events", [])
        
    except Exception as e:
        print(f"❌ LLM Error: {e}")
        return []

async def process_document_pipeline(document: DocumentModel):
    """Pura document process karne ka main function with status updates"""
    from app.utils.pdf_parser import extract_text_from_file

    try:
        # 1. Update Status: Processing Start
        await document.set({"status": "processing", "progress": 10})
        print(f"🚀 Processing: {document.filename}")

        text = extract_text_from_file(document.file_path)

        if not text.strip():
            await document.set({"status": "failed"})
            print("❌ No text extracted!")
            return

        # 2. Chunking
        chunks = [text[i:i+7000] for i in range(0, len(text), 7000)]
        all_extracted_events = []

        # 3. Process Chunks
        for i, chunk in enumerate(chunks):
            print(f"📦 Processing chunk {i+1}/{len(chunks)}...")
            
            # Progress update logic
            progress_val = 10 + int(((i + 1) / len(chunks)) * 70)
            await document.set({"progress": progress_val})

            events = await extract_events_from_llm(chunk)
            if events:
                all_extracted_events.extend(events)
            
            await asyncio.sleep(1) # Rate limit protection

        # 4. Saving Events
        print(f"💾 Saving {len(all_extracted_events)} events...")
        for event in all_extracted_events:
            t = TimelineModel(
                document_id=str(document.id),
                supabase_id=document.supabase_id,
                date=event.get("date", "N/A"),
                title=event.get("title", "Event"), # Added Title
                description=event.get("description", "No description"),
                involved_parties=event.get("involved_parties", []),
                significance=event.get("significance", "Medium")
            )
            await t.insert()

        # 5. Final update
        await document.set({
            "status": "completed", 
            "progress": 100,
            "processed": True # for backward compatibility
        })
        print("✅ Document Processed Successfully!")

    except Exception as e:
        print(f"💥 Pipeline Crash: {e}")
        await document.set({"status": "failed"})