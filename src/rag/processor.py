from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
import fitz # PyMuPDF
from typing import List, Dict, Any

class DocumentProcessor:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )

    def process_text(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        chunks = self.splitter.split_text(text)
        return [{"text": chunk, **metadata} for chunk in chunks]

    async def process_pdf(self, file_path: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        text = ""
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text()
        return self.process_text(text, metadata)

    async def load_directory(self, directory: str) -> List[Dict[str, Any]]:
        documents = []
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if filename.endswith(".txt"):
                with open(file_path, 'r') as f:
                    text = f.read()
                    documents.extend(self.process_text(text, {"source": filename}))
            elif filename.endswith(".pdf"):
                documents.extend(await self.process_pdf(file_path, {"source": filename}))
        return documents
