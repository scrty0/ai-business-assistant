import time
from aiogram import Router, types, F
from src.services.llm import OpenRouterLLM, MockLLM
from src.rag.vector_store import VectorStore
from src.rag.embeddings import LocalEmbedder
from src.rag.cache import ResponseCache
from src.infrastructure.models import User, Dialog
from src.core.ab_testing import get_ab_test_config
from src.core.config import settings
from sqlalchemy.ext.asyncio import AsyncSession
import logging

router = Router()
logger = logging.getLogger(__name__)

embedder = LocalEmbedder()
vector_store = VectorStore(embedder)
cache = ResponseCache()

@router.message(F.text & ~F.text.startswith("/"))
async def handle_question(message: types.Message, user: User, db_session: AsyncSession):
    start_time = time.time()
    query = message.text

    # 1. Check cache
    cached_answer = await cache.get(query)
    if cached_answer:
        await message.answer(cached_answer + "\n\n(From cache)")
        return

    # 2. Get A/B test config
    ab_config = get_ab_test_config(user.id)
    model_name = ab_config["model"] if ab_config else settings.LLM_MODEL
    system_prompt_base = ab_config["system_prompt"] if ab_config else "You are a helpful business assistant."
    prompt_version = ab_config["name"] if ab_config else "default"

    # 3. RAG Search
    context_docs = await vector_store.search(query)
    context_text = "\n".join([doc["text"] for doc in context_docs])
    
    # 4. LLM Generation
    system_prompt = f"{system_prompt_base}\n\nContext:\n{context_text}"
    
    if settings.USE_MOCK_LLM:
        llm = MockLLM()
    else:
        llm = OpenRouterLLM(settings.OPENROUTER_API_KEY, model_name)
    
    answer = await llm.generate(query, system_prompt)
    latency = time.time() - start_time
    
    # Simulated token usage calculation (4 chars ~ 1 token)
    tokens_used = (len(query) + len(system_prompt) + len(answer)) // 4
    
    # 5. Save to DB
    dialog = Dialog(
        user_id=user.id,
        question=query,
        answer=answer,
        prompt_version=prompt_version,
        model_name=model_name,
        latency=latency,
        tokens_used=tokens_used
    )
    db_session.add(dialog)
    await db_session.commit()
    
    # 6. Cache answer
    await cache.set(query, answer)
    
    # 7. Send answer with feedback buttons
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [
            types.InlineKeyboardButton(text="👍", callback_data=f"feedback:1:{dialog.id}"),
            types.InlineKeyboardButton(text="👎", callback_data=f"feedback:-1:{dialog.id}")
        ]
    ])
    
    await message.answer(answer, reply_markup=kb)

@router.callback_query(F.data.startswith("feedback:"))
async def handle_feedback(callback: types.CallbackQuery, db_session: AsyncSession):
    _, score, dialog_id = callback.data.split(":")
    from sqlalchemy import update
    await db_session.execute(
        update(Dialog).where(Dialog.id == int(dialog_id)).values(feedback=int(score))
    )
    await db_session.commit()
    await callback.answer("Thank you for your feedback!")
    await callback.message.edit_reply_markup(reply_markup=None)
