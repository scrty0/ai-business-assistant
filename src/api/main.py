from fastapi import FastAPI, Depends, UploadFile, File
from src.infrastructure.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from src.infrastructure.models import Dialog, User
from src.rag.processor import DocumentProcessor
from src.rag.vector_store import VectorStore
from src.rag.embeddings import LocalEmbedder
import shutil
import os

app = FastAPI(title="AI Business Assistant API")
processor = DocumentProcessor()
embedder = LocalEmbedder()
vector_store = VectorStore(embedder)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/api/v1/metrics")
async def get_metrics(db: AsyncSession = Depends(get_db)):
    total_users = await db.scalar(select(func.count(User.id)))
    total_dialogs = await db.scalar(select(func.count(Dialog.id)))
    avg_latency = await db.scalar(select(func.avg(Dialog.latency)))
    
    return {
        "total_users": total_users,
        "total_dialogs": total_dialogs,
        "avg_latency": float(avg_latency) if avg_latency else 0
    }

@app.post("/api/v1/kb/import")
async def import_document(file: UploadFile = File(...)):
    os.makedirs("data/uploads", exist_ok=True)
    file_path = f"data/uploads/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    if file.filename.endswith(".pdf"):
        chunks = await processor.process_pdf(file_path, {"source": file.filename})
    else:
        with open(file_path, "r") as f:
            text = f.read()
        chunks = processor.process_text(text, {"source": file.filename})
    
    texts = [c["text"] for c in chunks]
    metadatas = [{"source": c["source"]} for c in chunks]
    await vector_store.add_documents(texts, metadatas)
    
    return {"status": "success", "filename": file.filename, "chunks": len(chunks)}
