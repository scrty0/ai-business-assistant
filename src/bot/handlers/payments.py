from aiogram import Router, types, F, Bot
from aiogram.filters import Command
from src.infrastructure.models import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update

router = Router()

@router.message(Command("premium"))
async def cmd_premium(message: types.Message):
    await message.answer_invoice(
        title="Premium Access",
        description="Get priority support and expert prompts.",
        payload="premium_subscription",
        provider_token="", # Empty for Stars
        currency="XTR", # Telegram Stars
        prices=[types.LabeledPrice(label="Premium", amount=50)]
    )

@router.pre_checkout_query()
async def process_pre_checkout(pre_checkout_query: types.PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)

@router.message(F.successful_payment)
async def process_successful_payment(message: types.Message, user: User, db_session: AsyncSession):
    await db_session.execute(
        update(User).where(User.id == user.id).values(is_premium=True)
    )
    await db_session.commit()
    await message.answer("Congratulations! You are now a Premium user.")
