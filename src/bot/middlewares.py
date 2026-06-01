from aiogram import BaseMiddleware, types
from typing import Callable, Dict, Any, Awaitable
from src.infrastructure.database import AsyncSessionLocal
from src.infrastructure.models import User
from src.core.config import settings
from sqlalchemy import select

class DbSessionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[types.TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: types.TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        async with AsyncSessionLocal() as session:
            data["db_session"] = session
            return await handler(event, data)

class UserMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[types.TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: types.Update,
        data: Dict[str, Any]
    ) -> Any:
        tg_user = None
        if event.message:
            tg_user = event.message.from_user
        elif event.callback_query:
            tg_user = event.callback_query.from_user
            
        if tg_user:
            session = data["db_session"]
            result = await session.execute(select(User).where(User.id == tg_user.id))
            user = result.scalar_one_or_none()
            
            # Bootstrap admin role
            role = "admin" if tg_user.id in settings.ADMIN_IDS else "user"
            
            if not user:
                user = User(
                    id=tg_user.id,
                    username=tg_user.username,
                    full_name=tg_user.full_name,
                    role=role
                )
                session.add(user)
                await session.commit()
            elif user.role != role and tg_user.id in settings.ADMIN_IDS:
                user.role = role
                await session.commit()
            
            data["user"] = user
            
        return await handler(event, data)
