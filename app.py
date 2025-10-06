import os
import json
import imaplib
import email
from email.header import decode_header
from datetime import datetime
import io
import numpy as np
from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
import pytesseract
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
import platform
import google.generativeai as genai
import pypdf
import docx
import chromadb
from pdf2image import convert_from_bytes
from PIL import Image

# --- INITIAL CONFIGURATION ---
load_dotenv()

if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

IMAP_SERVER = os.getenv("IMAP_SERVER", "").strip()
EMAIL_USER = os.getenv("EMAIL_USER", "").strip()
EMAIL_PASS = os.getenv("EMAIL_PASS", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

if not all([IMAP_SERVER, EMAIL_USER, EMAIL_PASS, GEMINI_API_KEY]):
    raise ValueError("One or more required environment variables are missing.")

genai.configure(api_key=GEMINI_API_KEY)

# --- FIX: Corrected the Gemini model name to a valid identifier ---
analysis_model = genai.GenerativeModel('models/gemini-2.0-flash')
embedding_model_name = 'models/text-embedding-004'

app = FastAPI()
templates = Jinja2Templates(directory="templates")

DATABASE_URL = "sqlite:///./emails_v2.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

chroma_client = chromadb.PersistentClient(path="chroma_db_v2")
collection = chroma_client.get_or_create_collection(name="kmrl_documents")

class ProcessedEmail(Base):
    __tablename__ = "processed_emails"
    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(String, unique=True, nullable=False)
    subject = Column(String, nullable=False)
    sender = Column(String, nullable=False)
    summary = Column(Text, nullable=False)
    urgency = Column(String, nullable=False)
    department = Column(String, nullable=False)
    full_text = Column(Text, nullable=True)
    received_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def perform_ocr_on_pdf_bytes(pdf_bytes):
    full_text = ""
    try:
        print("    - Converting PDF pages to images for OCR...")
        images = convert_from_bytes(pdf_bytes)
        
        print(f"    - Pre-processing and running Tesseract OCR on {len(images)} page(s)...")
        for i, page_image in enumerate(images):
            processed_image = page_image.convert('L')
            page_text = pytesseract.image_to_string(processed_image)
            full_text += page_text + "\n\n--- Page End ---\n\n"
        
        print("    - OCR processing complete.")
        return full_text
    except Exception as e:
        print(f"    - An error occurred during OCR processing: {e}")
        return None

# --- CORE LOGIC (No changes below this point, only the OCR function is swapped) ---
def get_embedding(text):
    if not text or text.isspace(): return None
    try:
        return genai.embed_content(model=embedding_model_name, content=text, task_type="retrieval_document", title="KMRL Document")['embedding']
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return None

def get_gemini_analysis(text):
    if not text or text.isspace(): return None
    prompt = f"""Analyze the following document text from KMRL. Provide a raw JSON with "summary", "urgency" ('Urgent' or 'Normal'), and "department" ('Finance', 'Operations', 'HR', etc.). DOCUMENT TEXT: --- {text} ---"""
    try:
        response = analysis_model.generate_content(prompt)
        json_str = response.text.strip().replace('```json', '').replace('```', '')
        return json.loads(json_str)
    except Exception as e:
        print(f"Error processing Gemini response: {e}")
        return None

def extract_text_from_attachment(part):
    filename = part.get_filename()
    if not filename: return None, 
    
    content = ""
    payload = part.get_payload(decode=True)

    try:
        if filename.endswith(".pdf"):
            reader = pypdf.PdfReader(io.BytesIO(payload))
            for page in reader.pages:
                content += page.extract_text()
            
            if not content or len(content.strip()) < 20:
                print(f"    - PDF '{filename}' appears to be scanned. Attempting OCR...")
                content = perform_ocr_on_pdf_bytes(payload)

        elif filename.endswith(".docx"):
            doc = docx.Document(io.BytesIO(payload))
            for para in doc.paragraphs: content += para.text + "\n"
        elif filename.endswith(".txt"):
            content = payload.decode('utf-8', errors='ignore')
            
        return filename, content
    except Exception as e:
        print(f"    - Could not process file {filename} with standard methods: {e}")
        if filename.endswith(".pdf"):
            print("    - Fallback: Attempting OCR...")
            content = perform_ocr_on_pdf_bytes(payload)
            return filename, content
        return filename, None


def fetch_and_process_emails(db: Session):
    mail = None
    try:
        print(f"Step 1/6: Connecting to {IMAP_SERVER}...")
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        print("Step 2/6: Logging in...")
        mail.login(EMAIL_USER, EMAIL_PASS)
        mail.select("inbox")
        print("Step 3/6: Searching for UNSEEN emails...")
        status, messages = mail.search(None, "(UNSEEN)")
        if status != "OK": return
        
        email_ids = messages[0].split()
        if not email_ids:
            print("No new unseen emails found.")
            return
        
        EMAIL_FETCH_BATCH_SIZE = 100
        recent_email_ids_to_check = email_ids[-EMAIL_FETCH_BATCH_SIZE:]
        
        print(f"Step 4/6: Found {len(email_ids)} new emails. Checking the latest {len(recent_email_ids_to_check)}...")
        email_dates = []
        for email_id in recent_email_ids_to_check:
            _, data = mail.fetch(email_id, '(INTERNALDATE)')
            date_str_match = imaplib.re.search(r'INTERNALDATE\s*"(.*)"', data[0].decode())
            if date_str_match:
                try:
                    email_datetime = email.utils.parsedate_to_datetime(date_str_match.group(1).strip())
                    email_dates.append((email_datetime, email_id))
                except Exception: continue

        email_dates.sort(key=lambda x: x[0], reverse=True)
        latest_5_email_ids = [email_id for dt, email_id in email_dates[:5]]
        
        print(f"Step 5/6: Processing the latest {len(latest_5_email_ids)} emails...")
        for email_id in latest_5_email_ids:
            _, msg_data = mail.fetch(email_id, "(RFC822)")
            msg = email.message_from_bytes(msg_data[0][1])
            message_id = msg.get("Message-ID")

            if db.query(ProcessedEmail).filter_by(message_id=message_id).first():
                print(f"  - Email with Message-ID {message_id} already processed. Marking as seen and skipping.")
                mail.store(email_id, '+FLAGS', '\\Seen')
                continue

            subject = str(email.header.make_header(email.header.decode_header(msg['Subject'])))
            sender = str(email.header.make_header(email.header.decode_header(msg['From'])))
            
            print(f"  - Processing email from '{sender}'")
            full_document_text = ""
            for part in msg.walk():
                if part.get_content_type() == "text/plain" and "attachment" not in str(part.get("Content-Disposition")):
                    full_document_text += part.get_payload(decode=True).decode()
                if "attachment" in str(part.get("Content-Disposition")):
                    fname, text = extract_text_from_attachment(part)
                    if text: full_document_text += f"\n\n--- Attachment: {fname} ---\n{text}"
            
            if full_document_text:
                print("    - Generating embedding...")
                embedding = get_embedding(full_document_text)
                print("    - Generating analysis...")
                analysis = get_gemini_analysis(full_document_text)

                if analysis and embedding:
                    print("    - Analysis and embedding successful. Saving to database...")
                    new_email = ProcessedEmail(message_id=message_id, subject=subject, sender=sender, summary=analysis.get('summary', 'N/A'), urgency=analysis.get('urgency', 'Normal'), department=analysis.get('department', 'Unclassified'), full_text=full_document_text)
                    db.add(new_email)
                    db.commit()
                    db.refresh(new_email)
                    
                    collection.add(embeddings=[embedding], documents=[full_document_text], metadatas=[{"sender": sender, "subject": subject, "department": analysis.get('department')}], ids=[str(new_email.id)])
                    print(f"    - Successfully processed and stored email.")
                else:
                    print("    - WARNING: Failed to get analysis or embedding. Skipping database entry.")
            
            mail.store(email_id, '+FLAGS', '\\Seen')
        print("Step 6/6: Finished processing.")
    except Exception as e:
        print(f"--- AN ERROR OCCURRED ---: {e}")
    finally:
        if mail: mail.logout()

@app.on_event("startup")
async def startup_event():
    print("--- Application Startup: Performing initial email fetch... ---")
    db = SessionLocal()
    try:
        fetch_and_process_emails(db)
        print("--- Startup email fetch complete. ---")
    finally:
        db.close()

@app.api_route("/", response_class=HTMLResponse, methods=["GET", "HEAD"])
def root(request: Request, db: Session = Depends(get_db)):
    emails = db.query(ProcessedEmail).order_by(ProcessedEmail.received_at.desc()).all()
    return templates.TemplateResponse("index.html", {"request": request, "emails": emails})

@app.post("/fetch-emails", response_class=RedirectResponse)
def trigger_fetch_emails(db: Session = Depends(get_db)):
    fetch_and_process_emails(db)
    return RedirectResponse(url="/", status_code=303)

@app.get("/search", response_class=HTMLResponse)
def search(request: Request, query: str, db: Session = Depends(get_db)):
    if not query:
        return RedirectResponse(url="/")
    print(f"\n--- SEMANTIC SEARCH INITIATED for query: '{query}' ---")
    query_embedding = genai.embed_content(model=embedding_model_name, content=query, task_type="retrieval_query")['embedding']
    results = collection.query(query_embeddings=[query_embedding], n_results=10)
    ids = [int(id) for id in results['ids'][0]]
    if not ids:
        return templates.TemplateResponse("index.html", {"request": request, "emails": [], "search_query": query})
    found_emails = db.query(ProcessedEmail).filter(ProcessedEmail.id.in_(ids)).all()
    ordered_emails = sorted(found_emails, key=lambda e: ids.index(e.id))
    return templates.TemplateResponse("index.html", {"request": request, "emails": ordered_emails, "search_query": query})

