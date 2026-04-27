import httpx
from typing import Optional, Dict, Any
from app.config import settings
from app.utils.logger import log
import hmac
import hashlib
import json

class WebhookService:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def send_webhook(self, url: str, event: str, data: Dict[str, Any], account_id: str):
        if not url:
            return
        
        payload = {
            "event": event,
            "account_id": account_id,
            "data": data,
            "timestamp": str(__import__('datetime').datetime.now())
        }
        
        try:
            headers = {"Content-Type": "application/json"}
            if settings.WEBHOOK_SECRET:
                signature = hmac.new(
                    settings.WEBHOOK_SECRET.encode(),
                    json.dumps(payload).encode(),
                    hashlib.sha256
                ).hexdigest()
                headers["X-Webhook-Signature"] = signature
            
            response = await self.client.post(url, json=payload, headers=headers)
            log.info(f"Webhook sent: {event} to {url} - Status: {response.status_code}")
        except Exception as e:
            log.error(f"Webhook failed: {event} to {url} - Error: {e}")
    
    async def close(self):
        await self.client.aclose()

webhook_service = WebhookService()
