from typing import Dict
from app.services.instagram_client import InstagramClientManager
from app.database.models import Account
from loguru import logger as log

class ConnectionManager:
    def __init__(self):
        self.connections: Dict[str, InstagramClientManager] = {}
    
    async def add_connection(self, account: Account) -> InstagramClientManager:
        client = InstagramClientManager(
            account_id=account.id,
            username=account.username,
            encrypted_password=account.password_encrypted
        )
        self.connections[account.id] = client
        return client
    
    async def get_connection(self, account_id: str) -> InstagramClientManager:
        return self.connections.get(account_id)
    
    async def remove_connection(self, account_id: str):
        if account_id in self.connections:
            await self.connections[account_id].disconnect()
            del self.connections[account_id]
    
    async def get_status(self, account_id: str) -> str:
        client = self.connections.get(account_id)
        if not client:
            return "disconnected"
        return "connected" if client.is_connected() else "disconnected"
    
    def list_connected(self):
        return [acc_id for acc_id, client in self.connections.items() if client.is_connected()]

connection_manager = ConnectionManager()
