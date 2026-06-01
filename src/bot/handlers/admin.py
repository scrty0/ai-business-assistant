from aiogram import Router, types, F, Bot
from aiogram.filters import Command
from src.bot.utils import require_role
from src.infrastructure.models import Dialog, User
from src.workers.pdf_generator import generate_pdf_report
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
import datetime
import os

router = Router()

@router.message(Command("report"))
@require_role(["admin", "manager"])
async def cmd_report(message: types.Message, user: User, db_session: AsyncSession, bot: Bot):
    # Gather stats
    total_dialogs = await db_session.scalar(select(func.count(Dialog.id)))
    avg_latency = await db_session.scalar(select(func.avg(Dialog.latency)))
    feedback_sum = await db_session.scalar(select(func.sum(Dialog.feedback)))
    
    data = {
        "total_dialogs": total_dialogs or 0,
        "avg_latency": round(float(avg_latency), 2) if avg_latency else 0,
        "feedback_score": feedback_sum or 0,
        "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    os.makedirs("data/reports", exist_ok=True)
    report_path = f"data/reports/report_{datetime.datetime.now().timestamp()}.pdf"
    
    # Generate PDF
    generate_pdf_report(data, report_path)
    
    # Send PDF
    await message.answer_document(
        types.FSInputFile(report_path),
        caption="Here is the current usage report."
    )
