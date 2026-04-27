from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.base import get_db
from app.database.models import Account
from app.services.connection_manager import connection_manager
from app.services.account_service import AccountService
from app.middleware.auth import verify_admin
from typing import Optional, List
import logging

router = APIRouter()
log = logging.getLogger(__name__)

@router.get("/{account_id}/profile")
async def get_profile(
    account_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    client = await connection_manager.get_connection(account_id)
    if not client or not client.is_connected():
        raise HTTPException(400, "Account not connected")
    return await client.get_profile()

@router.get("/{account_id}/followers")
async def get_followers(
    account_id: str,
    amount: int = 50,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    client = await connection_manager.get_connection(account_id)
    if not client or not client.is_connected():
        raise HTTPException(400, "Account not connected")
    return await client.get_followers(amount)

@router.get("/{account_id}/following")
async def get_following(
    account_id: str,
    amount: int = 50,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    client = await connection_manager.get_connection(account_id)
    if not client or not client.is_connected():
        raise HTTPException(400, "Account not connected")
    return await client.get_following(amount)

@router.get("/{account_id}/medias")
async def get_medias(
    account_id: str,
    amount: int = 20,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    client = await connection_manager.get_connection(account_id)
    if not client or not client.is_connected():
        raise HTTPException(400, "Account not connected")
    return await client.get_medias(amount)

@router.get("/{account_id}/stories")
async def get_stories(
    account_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    client = await connection_manager.get_connection(account_id)
    if not client or not client.is_connected():
        raise HTTPException(400, "Account not connected")
    return await client.get_stories()

@router.post("/{account_id}/message/send")
async def send_message(
    account_id: str,
    user_id: str,
    text: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    client = await connection_manager.get_connection(account_id)
    if not client or not client.is_connected():
        raise HTTPException(400, "Account not connected")
    try:
        result = await client.send_message(user_id, text)
        return {"success": True, "message_id": result.id}
    except Exception as e:
        raise HTTPException(400, str(e))

@router.get("/{account_id}/conversations")
async def get_conversations(
    account_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    client = await connection_manager.get_connection(account_id)
    if not client or not client.is_connected():
        raise HTTPException(400, "Account not connected")
    try:
        threads = client.client.direct_threads(amount=20)
        return [
            {
                "thread_id": str(t.id),
                "users": [{"id": u.pk, "username": u.username} for u in t.users],
                "last_message": t.last_message.text if t.last_message else None,
                "unread_count": t.unread_count,
            } for t in threads
        ]
    except Exception as e:
        raise HTTPException(400, str(e))

@router.get("/{account_id}/conversations/{thread_id}/messages")
async def get_messages(
    account_id: str,
    thread_id: str,
    amount: int = 50,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(verify_admin)
):
    client = await connection_manager.get_connection(account_id)
    if not client or not client.is_connected():
        raise HTTPException(400, "Account not connected")
    try:
        messages = client.client.direct_messages(thread_id, amount=amount)
        return [
            {
                "message_id": str(m.id),
                "text": m.text,
                "user_id": str(m.user_id),
                "timestamp": m.timestamp,
                "is_from_me": m.user_id == client.client.user_id,
            } for m in messages
        ]
    except Exception as e:
        raise HTTPException(400, str(e))
