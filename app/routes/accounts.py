from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.base import get_db
from app.database.models import Account
from app.services.account_service import AccountService
from app.services.connection_manager import connection_manager, connection_manager as cm
from app.services.webhook_service import webhook_service
from app.middleware.auth import verify_admin
from pydantic import BaseModel
from typing import List, Optional
import logging

router = APIRouter()
log = logging.getLogger(__name__)

class AccountCreate(BaseModel):
    username: str
    password: str
    webhook_url: Optional[str] = None

class AccountUpdate(BaseModel):
    password: Optional[str] = None
    webhook_url: Optional[str] = None

@router.post("", status_code=201)
async def create_account(
    data: AccountCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    service = AccountService(db)
    account = await service.create_account(data.username, data.password, data.webhook_url)
    return {"id": account.id, "username": account.username}

@router.get("", response_model=List[dict])
async def list_accounts(db: AsyncSession = Depends(get_db), user: dict = Depends(verify_admin)):
    service = AccountService(db)
    accounts = await service.list_accounts()
    return [
        {
            "id": a.id,
            "username": a.username,
            "is_connected": a.is_connected,
            "last_connected": a.last_connected,
            "created_at": a.created_at
        } for a in accounts
    ]

@router.get("/{account_id}")
async def get_account(account_id: str, db: AsyncSession = Depends(get_db), user: dict = Depends(verify_admin)):
    service = AccountService(db)
    account = await service.get_account(account_id)
    if not account:
        raise HTTPException(404, "Account not found")
    return account

@router.put("/{account_id}")
async def update_account(
    account_id: str,
    data: AccountUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    service = AccountService(db)
    updates = {}
    if data.password:
        updates['password'] = data.password
    if data.webhook_url is not None:
        updates['webhook_url'] = data.webhook_url
    account = await service.update_account(account_id, **updates)
    return {"success": True}

@router.delete("/{account_id}")
async def delete_account(
    account_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    await cm.remove_connection(account_id)
    service = AccountService(db)
    await service.delete_account(account_id)
    return {"success": True}

@router.post("/{account_id}/connect")
async def connect_account(
    account_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    service = AccountService(db)
    account = await service.get_account(account_id)
    if not account:
        raise HTTPException(404, "Account not found")
    
    client = await cm.add_connection(account)
    result = await client.connect()
    
    if result["success"]:
        await service.set_connection_status(account_id, True)
        background_tasks.add_task(
            webhook_service.send_webhook,
            account.webhook_url,
            "account_connected",
            {"username": account.username},
            account_id
        )
    return result

@router.post("/{account_id}/disconnect")
async def disconnect_account(
    account_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    service = AccountService(db)
    account = await service.get_account(account_id)
    await cm.remove_connection(account_id)
    await service.set_connection_status(account_id, False)
    return {"success": True}

@router.get("/{account_id}/status")
async def get_status(
    account_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    status = await cm.get_status(account_id)
    return {"account_id": account_id, "status": status}
