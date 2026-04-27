from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from app.database.models import Account, Log
from app.utils.encryption import encrypt_password, decrypt_password
from app.utils.logger import log_event
from typing import List, Optional, Dict, Any
import json

class AccountService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_account(self, username: str, password: str, webhook_url: str = None) -> Account:
        encrypted_password = encrypt_password(password)
        account = Account(
            username=username,
            password_encrypted=encrypted_password,
            webhook_url=webhook_url,
            is_connected=False
        )
        self.db.add(account)
        await self.db.flush()
        await log_event(self.db, account.id, "INFO", "account_created", f"Account {username} created")
        return account
    
    async def get_account(self, account_id: str) -> Optional[Account]:
        result = await self.db.execute(select(Account).where(Account.id == account_id))
        return result.scalar_one_or_none()
    
    async def get_account_by_username(self, username: str) -> Optional[Account]:
        result = await self.db.execute(select(Account).where(Account.username == username))
        return result.scalar_one_or_none()
    
    async def list_accounts(self) -> List[Account]:
        result = await self.db.execute(select(Account).order_by(Account.created_at.desc()))
        return result.scalars().all()
    
    async def update_account(self, account_id: str, **kwargs) -> Optional[Account]:
        if 'password' in kwargs and kwargs['password']:
            kwargs['password_encrypted'] = encrypt_password(kwargs.pop('password'))
        await self.db.execute(update(Account).where(Account.id == account_id).values(**kwargs))
        return await self.get_account(account_id)
    
    async def delete_account(self, account_id: str):
        await self.db.execute(delete(Account).where(Account.id == account_id))
        await log_event(self.db, account_id, "INFO", "account_deleted", "Account deleted")
    
    async def update_session(self, account_id: str, session_data: dict):
        await self.db.execute(
            update(Account).where(Account.id == account_id).values(session_data=json.dumps(session_data))
        )
    
    async def set_connection_status(self, account_id: str, status: bool):
        await self.db.execute(
            update(Account).where(Account.id == account_id).values(is_connected=status)
        )
