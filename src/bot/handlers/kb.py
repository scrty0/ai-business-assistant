from aiogram import Router, types, F, Bot
from aiogram.filters import Command
from src.bot.utils import require_role
from src.rag.processor import DocumentProcessor
from src.rag.vector_store import VectorStore
from src.rag.embeddings import LocalEmbedder
import os

router = Router()
processor = DocumentProcessor()
embedder = LocalEmbedder()
vector_store = VectorStore(embedder)

@router.message(Command("upload"))
@require_role(["admin", "manager"])
async def cmd_upload(message: types.Message, user: User):
    await message.answer("Please upload a .txt or .pdf file to add to the knowledge base.")

@router.message(F.document & (F.document.file_name.endswith(".txt") | F.document.file_name.endswith(".pdf")))
@require_role(["admin", "manager"])
async def handle_document_upload(message: types.Message, user: User, bot: Bot):
    document = message.document
    file_info = await bot.get_file(document.file_id)
    
    os.makedirs("data/uploads", exist_ok=True)
    file_path = f"data/uploads/{document.file_name}"
    await bot.download_file(file_info.file_path, file_path)
    
    if document.file_name.endswith(".pdf"):
        chunks = await processor.process_pdf(file_path, {"source": document.file_name})
    else:
        with open(file_path, "r") as f:
            text = f.read()
        chunks = processor.process_text(text, {"source": document.file_name})
    
    texts = [c["text"] for c in chunks]
    metadatas = [{"source": c["source"]} for c in chunks]
    
    await vector_store.add_documents(texts, metadatas)
    
    await message.answer(f"✅ Document '{document.file_name}' indexed successfully!")
