from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.account_service import AccountService
from app.services.connection_manager import connection_manager
from app.services.webhook_service import webhook_service
from app.database.models import Account
import logging

log = logging.getLogger(__name__)

class AccountController:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.service = AccountService(db)
    
    async def create_and_connect(self, username: str, password: str, webhook_url: str = None):
        account = await self.service.create_account(username, password, webhook_url)
        return account
    
    async def connect_account(self, account_id: str):
        account = await self.service.get_account(account_id)
        if not account:
            raise HTTPException(404, "Account not found")
        
        client = await connection_manager.add_connection(account)
        result = await client.connect()
        
        if result["success"]:
            await self.service.set_connection_status(account_id, True)
            await webhook_service.send_webhook(
                account.webhook_url,
                "account_connected",
                {"username": account.username},
                account_id
            )
        return result
    
    async def disconnect_account(self, account_id: str):
        account = await self.service.get_account(account_id)
        await connection_manager.remove_connection(account_id)
        await self.service.set_connection_status(account_id, False)
        
        if account and account.webhook_url:
            await webhook_service.send_webhook(
                account.webhook_url,
                "account_disconnected",
                {"username": account.username},
                account_id
            )
        return {"success": True}
