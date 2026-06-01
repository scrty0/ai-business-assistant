from src.core.config import settings
from src.infrastructure.database import AsyncSessionLocal
from src.services.google_sheets import GoogleSheetsService
from sqlalchemy import select, func
from src.infrastructure.models import Dialog
from arq import cron
import datetime

async def generate_weekly_report(ctx):
    async with AsyncSessionLocal() as db:
        # Get last 7 days stats
        one_week_ago = datetime.datetime.now() - datetime.timedelta(days=7)
        
        result = await db.execute(
            select(
                func.count(Dialog.id),
                func.avg(Dialog.latency),
                func.sum(Dialog.tokens_used)
            ).where(Dialog.created_at >= one_week_ago)
        )
        count, avg_latency, total_tokens = result.fetchone()
        
        # Log to Google Sheets
        gs = GoogleSheetsService()
        gs.append_row("Weekly Reports", [
            datetime.datetime.now().isoformat(),
            count or 0,
            float(avg_latency) if avg_latency else 0,
            total_tokens or 0
        ])
        
        print(f"Report generated: {count} dialogs in the last week.")

class WorkerSettings:
    redis_settings = settings.REDIS_URL
    functions = [generate_weekly_report]
    cron_jobs = [
        # Run every Monday at 9:00
        cron(generate_weekly_report, hour=9, minute=0, weekday=0)
    ]
