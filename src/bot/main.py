import asyncio
from aiogram import Bot, Dispatcher
from src.core.config import settings
from src.core.logger import setup_logging, logger
from src.bot.middlewares import DbSessionMiddleware, UserMiddleware
from src.bot.handlers import base, rag, crm, payments, admin, kb

async def main():
    setup_logging()
    
    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher()

    # Register middlewares
    dp.update.outer_middleware(DbSessionMiddleware())
    dp.message.middleware(UserMiddleware())
    dp.callback_query.middleware(UserMiddleware())

    # Register routers
    dp.include_router(base.router)
    dp.include_router(rag.router)
    dp.include_router(crm.router)
    dp.include_router(payments.router)
    dp.include_router(admin.router)
    dp.include_router(kb.router)

    if settings.BOT_MODE == "webhook":
        logger.info("Starting bot in webhook mode...")
        # Webhook setup logic would go here (set_webhook, start_webhook_server)
        # For demo purposes, we'll keep it simple or log it.
        # await bot.set_webhook(...)
    else:
        logger.info("Starting bot in polling mode...")
        await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
