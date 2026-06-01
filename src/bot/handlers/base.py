from aiogram import Router, types
from aiogram.filters import CommandStart, Command
from src.infrastructure.models import User

router = Router()

@router.message(CommandStart())
async def cmd_start(message: types.Message, user: User):
    await message.answer(
        f"Hello, {user.full_name}! I am your AI Business Assistant.\n\n"
        "I can answer questions based on our knowledge base, create leads in CRM, "
        "and generate business reports.\n\n"
        "Try asking me something or use /help to see available commands."
    )

@router.message(Command("help"))
async def cmd_help(message: types.Message):
    help_text = (
        "Available commands:\n"
        "/start - Start the bot\n"
        "/help - Show this help message\n"
        "/create_lead - Create a new lead in CRM\n"
        "/report - Get a summary report (Admin/Manager)\n"
        "/upload - Upload a PDF document (Manager/Admin)\n"
        "/premium - Upgrade to premium features"
    )
    await message.answer(help_text)
