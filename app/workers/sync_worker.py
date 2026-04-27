from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
from app.database.base import Base
from app.database.models import Account
from app.services.connection_manager import connection_manager
from app.services.account_service import AccountService
from app.config import settings
from app.utils.logger import log
import asyncio

engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal_worker = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

scheduler = AsyncIOScheduler()

async def sync_account_data(account_id: str):
    client = await connection_manager.get_connection(account_id)
    if not client or not client.is_connected():
        return
    try:
        profile = await client.get_profile()
        async with AsyncSessionLocal_worker() as db:
            service = AccountService(db)
            await service.update_account(account_id, profile_data=profile)
            await db.commit()
        log.info(f"Synced profile for {client.username}")
    except Exception as e:
        log.error(f"Sync failed for {account_id}: {e}")

async def sync_all_accounts():
    async with AsyncSessionLocal_worker() as db:
        result = await db.execute(select(Account).where(Account.is_connected == True))
        accounts = result.scalars().all()
        for account in accounts:
            await sync_account_data(account.id)

def start_scheduler():
    scheduler.add_job(
        sync_all_accounts,
        IntervalTrigger(minutes=settings.SYNC_INTERVAL_MINUTES),
        id="sync_accounts",
        replace_existing=True
    )
    scheduler.start()
    log.info(f"Scheduler started with {settings.SYNC_INTERVAL_MINUTES}min interval")

def stop_scheduler():
    scheduler.shutdown()
    log.info("Scheduler stopped")
