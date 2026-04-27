from aiograpi import Client
from aiograpi.exceptions import (
    ChallengeRequired, TwoFactorRequired, BadPassword, 
    LoginRequired, PleaseWaitFewMinutes, ClientError, ClientLoginRequired
)
from app.config import settings
from app.utils.encryption import decrypt_password
from app.utils.logger import log
from typing import Optional, Dict, Any, List
import json
from pathlib import Path

class InstagramClientManager:
    def __init__(self, account_id: str, username: str, encrypted_password: str):
        self.account_id = account_id
        self.username = username
        self.encrypted_password = encrypted_password
        self.client: Optional[Client] = None
        self.session_file = Path(settings.SESSIONS_DIR) / f"{account_id}.json"
        self._last_message_id: Optional[str] = None
        
    def _create_client(self) -> Client:
        client = Client()
        client.delay_range = [1, 3]
        return client
    
    async def connect(self) -> Dict[str, Any]:
        try:
            self.client = self._create_client()
            password = decrypt_password(self.encrypted_password)
            
            if self.session_file.exists():
                log.info(f"Loading session for {self.username}")
                try:
                    with open(self.session_file, 'r') as f:
                        session_data = json.load(f)
                    self.client.set_settings(session_data)
                    await self.client.get_profile_info(self.username)
                    log.info(f"Session loaded successfully for {self.username}")
                    return {"success": True, "message": "Connected using saved session"}
                except Exception as e:
                    log.warning(f"Session invalid for {self.username}: {e}")
            
            log.info(f"Logging in {self.username}")
            await self.client.login(self.username, password)
            
            with open(self.session_file, 'w') as f:
                json.dump(self.client.get_settings(), f)
            
            log.info(f"Login successful for {self.username}")
            return {"success": True, "message": "Connected with new login"}
            
        except ChallengeRequired as e:
            log.error(f"Challenge required for {self.username}: {e}")
            return {"success": False, "error": "challenge_required", "message": str(e)}
        except TwoFactorRequired as e:
            log.error(f"2FA required for {self.username}: {e}")
            return {"success": False, "error": "2fa_required", "message": str(e)}
        except BadPassword as e:
            log.error(f"Bad password for {self.username}: {e}")
            return {"success": False, "error": "bad_password", "message": str(e)}
        except PleaseWaitFewMinutes as e:
            log.error(f"Rate limited for {self.username}: {e}")
            return {"success": False, "error": "rate_limited", "message": str(e)}
        except Exception as e:
            log.error(f"Connection failed for {self.username}: {e}")
            return {"success": False, "error": "connection_failed", "message": str(e)}
    
    async def disconnect(self):
        if self.client:
            try:
                self.client.logout()
            except:
                pass
            self.client = None
        log.info(f"Disconnected {self.username}")
    
    def is_connected(self) -> bool:
        return self.client is not None
    
    async def get_profile(self) -> Dict[str, Any]:
        if not self.client:
            raise Exception("Not connected")
        user = await self.client.user_info(self.client.user_id)
        return {
            "username": user.username,
            "full_name": user.full_name,
            "biography": user.biography,
            "follower_count": user.follower_count,
            "following_count": user.following_count,
            "media_count": user.media_count,
            "profile_pic_url": user.profile_pic_url,
            "is_private": user.is_private,
            "is_verified": user.is_verified,
        }
    
    async def get_followers(self, amount: int = 50):
        if not self.client:
            raise Exception("Not connected")
        return await self.client.user_followers(self.client.user_id, amount=amount)
    
    async def get_following(self, amount: int = 50):
        if not self.client:
            raise Exception("Not connected")
        return await self.client.user_following(self.client.user_id, amount=amount)
    
    async def get_medias(self, amount: int = 20):
        if not self.client:
            raise Exception("Not connected")
        return await self.client.user_medias(self.client.user_id, amount=amount)
    
    async def get_stories(self):
        if not self.client:
            raise Exception("Not connected")
        return await self.client.user_stories(self.client.user_id)
    
    async def send_message(self, user_id: str, text: str):
        if not self.client:
            raise Exception("Not connected")
        return await self.client.direct_send(text, [user_id])
    
    async def get_direct_messages(self, thread_id: str, amount: int = 20):
        if not self.client:
            raise Exception("Not connected")
        return await self.client.direct_messages(thread_id, amount=amount)
    
    async def get_direct_threads(self, amount: int = 20):
        if not self.client:
            raise Exception("Not connected")
        return await self.client.direct_threads(amount=amount)
    
    async def check_new_messages(self) -> List[Dict[str, Any]]:
        """Verifica novas mensagens recebidas"""
        if not self.client:
            return []
        
        try:
            threads = await self.client.direct_threads(amount=10)
            new_messages = []
            
            for thread in threads:
                if not thread.messages:
                    continue
                    
                latest_message = thread.messages[0]
                
                if self._last_message_id and latest_message.id == self._last_message_id:
                    break
                
                if not self._last_message_id:
                    self._last_message_id = latest_message.id
                    break
                
                if latest_message.id != self._last_message_id:
                    for msg in reversed(thread.messages):
                        if msg.id == self._last_message_id:
                            break
                        if not msg.is_from_me:
                            new_messages.append({
                                "thread_id": str(thread.id),
                                "message_id": str(msg.id),
                                "text": msg.text,
                                "user_id": str(msg.user_id),
                                "timestamp": msg.timestamp,
                                "is_from_me": False
                            })
                    self._last_message_id = latest_message.id
                    break
            
            return new_messages
        except Exception as e:
            log.error(f"Error checking messages for {self.username}: {e}")
            return []
