from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from app.database.base import get_db
from app.database.models import Log, Account
from app.middleware.auth import verify_admin
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter()

class LogResponse(BaseModel):
    id: str
    account_id: Optional[str]
    level: str
    event: str
    message: str
    created_at: str

@router.get("/logs")
async def get_logs(
    account_id: Optional[str] = None,
    level: Optional[str] = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    query = select(Log).order_by(desc(Log.created_at)).limit(limit)
    if account_id:
        query = query.where(Log.account_id == account_id)
    if level:
        query = query.where(Log.level == level)
    result = await db.execute(query)
    logs = result.scalars().all()
    return [
        {
            "id": l.id,
            "account_id": l.account_id,
            "level": l.level,
            "event": l.event,
            "message": l.message,
            "metadata": l.metadata,
            "created_at": l.created_at.isoformat() if l.created_at else None
        } for l in logs
    ]

@router.get("/stats")
async def get_stats(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    total_accounts = await db.execute(select(func.count(Account.id)))
    connected_accounts = await db.execute(select(func.count(Account.id)).where(Account.is_connected == True))
    return {
        "total_accounts": total_accounts.scalar(),
        "connected_accounts": connected_accounts.scalar(),
    }

@router.post("/reconnect/{account_id}")
async def reconnect_account(
    account_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    from app.services.connection_manager import connection_manager
    from app.services.account_service import AccountService
    
    service = AccountService(db)
    account = await service.get_account(account_id)
    if not account:
        return {"error": "Account not found"}
    
    await connection_manager.remove_connection(account_id)
    client = await connection_manager.add_connection(account)
    result = await client.connect()
    
    if result["success"]:
        await service.set_connection_status(account_id, True)
    return result
