import pytest
from src.services.llm import MockLLM
from src.rag.embeddings import LocalEmbedder
from src.rag.cache import ResponseCache
import unittest.mock

@pytest.mark.asyncio
async def test_mock_llm():
    llm = MockLLM()
    response = await llm.generate("Hello")
    assert "[MOCK ANSWER]" in response

@pytest.mark.asyncio
async def test_local_embedder():
    # This might download a model, so it might be slow. 
    # For a quick test we can mock it if needed, but let's try a small one.
    embedder = LocalEmbedder(model_name="sentence-transformers/all-MiniLM-L6-v2")
    embedding = await embedder.embed_query("test query")
    assert isinstance(embedding, list)
    assert len(embedding) > 0

@pytest.mark.asyncio
async def test_cache():
    with unittest.mock.patch("redis.asyncio.from_url") as mock_redis:
        mock_instance = mock_redis.return_value
        
        # Mock the async get method
        async def mock_get(*args, **kwargs):
            return "cached_answer"
        mock_instance.get = mock_get
        
        cache = ResponseCache()
        answer = await cache.get("test query")
        assert answer == "cached_answer"
