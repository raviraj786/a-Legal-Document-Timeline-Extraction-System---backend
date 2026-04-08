import fitz  # PyMuPDF
from PIL import Image
import pytesseract
import io
from docx import Document as DocxDocument
import os

# ✅ ADD THIS LINE (VERY IMPORTANT)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def extract_text_from_file(file_path: str) -> str:
    """
    Extracts text from PDF, DOCX, and Images with fallback to OCR for scanned PDFs.
    """
    if not os.path.exists(file_path):
        return ""

    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext == ".pdf":
            text = ""

            with fitz.open(file_path) as pdf:
                for page in pdf:

                    # Try normal extraction
                    page_text = page.get_text()

                    # If empty → use OCR
                    if not page_text.strip():
                        pix = page.get_pixmap()
                        img = Image.open(io.BytesIO(pix.tobytes()))

                        page_text = pytesseract.image_to_string(img)

                    text += page_text + "\n"

            return text

        elif ext in [".png", ".jpg", ".jpeg"]:

            return pytesseract.image_to_string(Image.open(file_path))

        elif ext == ".docx":

            doc = DocxDocument(file_path)

            return "\n".join([p.text for p in doc.paragraphs])

        return ""

    except Exception as e:

        print(f"Error extracting text from {file_path}: {e}")

        return ""
