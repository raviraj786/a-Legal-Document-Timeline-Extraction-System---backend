# Legal Document Timeline Extraction System – Backend

## Overview

This is the FastAPI backend for the Legal Document Timeline Extraction System.

The backend provides REST APIs for authentication, document upload, background processing, and timeline extraction using AI/LLM.

It uses MongoDB for storing application data and Supabase Auth for authentication.

---

## Tech Stack

- FastAPI (Python 3.11)
- MongoDB
- Motor (async MongoDB driver)

- Beanie ODM
- Supabase Auth (JWT validation)
- PyPDF2 / pdfplumber (PDF text extraction)
- Async background processing (asyncio)
- Python threading (Pub/Sub simulation)
- Pydantic (data validation)

---

## Features

- User sync with Supabase authentication
- Upload PDF documents
- Store document metadata in MongoDB
- Store PDF files in local filesystem
- Async background document processing
- Extract text from PDFs
- Chunk text into smaller sections
- Extract timeline events using LLM
- Store timeline events in MongoDB
- Document status tracking

---

## Project Structure



.venv\Scripts\activate
uvicorn app.main:app --reload