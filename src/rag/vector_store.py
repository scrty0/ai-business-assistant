from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from src.core.config import settings
from src.rag.embeddings import BaseEmbedder
from typing import List, Dict, Any
import uuid

class VectorStore:
    def __init__(self, embedder: BaseEmbedder):
        self.client = AsyncQdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
        self.embedder = embedder
        self.collection_name = settings.QDRANT_COLLECTION

    async def ensure_collection(self, vector_size: int):
        collections = await self.client.get_collections()
        exists = any(c.name == self.collection_name for c in collections.collections)
        if not exists:
            await self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
            )

    async def add_documents(self, texts: List[str], metadatas: List[Dict[str, Any]]):
        embeddings = await self.embedder.embed_documents(texts)
        if not embeddings:
            return
        
        await self.ensure_collection(len(embeddings[0]))
        
        points = [
            PointStruct(
                id=str(uuid.uuid4()), 
                vector=embeddings[i], 
                payload={"text": texts[i], **metadatas[i]}
            ) for i in range(len(texts))
        ]
        
        await self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )

    async def search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        query_vector = await self.embedder.embed_query(query)
        results = await self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit
        )
        return [hit.payload for hit in results]
