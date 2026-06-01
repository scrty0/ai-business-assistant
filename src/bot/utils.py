from functools import wraps
from aiogram import types
from typing import List
from src.infrastructure.models import User

def require_role(allowed_roles: List[str]):
    def decorator(func):
        @wraps(func)
        async def wrapper(event: types.Message | types.CallbackQuery, *args, **kwargs):
            user: User = kwargs.get("user")
            if not user or user.role not in allowed_roles:
                if isinstance(event, types.Message):
                    await event.answer("🚫 Access denied. You don't have the required permissions.")
                else:
                    await event.answer("🚫 Access denied.", show_alert=True)
                return
            return await func(event, *args, **kwargs)
        return wrapper
    return decorator
