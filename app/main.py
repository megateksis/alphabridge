from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
import logging
import json
import asyncio

from app.database.base import get_db, init_db
from app.database.models import Account
from app.services.connection_manager import connection_manager
from app.services.webhook_service import webhook_service
from app.middleware.auth import create_access_token, get_current_user, verify_admin
from app.routes import accounts, instagram, admin, auth
from app.config import settings
from app.utils.logger import log

templates = Jinja2Templates(directory="web/templates")

@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("Starting AlphaBridge...")
    await init_db()
    log.info("Database initialized")
    from app.workers.sync_worker import start_scheduler
    start_scheduler()
    log.info("Scheduler started")
    yield
    from app.workers.sync_worker import stop_scheduler
    stop_scheduler()
    await webhook_service.close()
    log.info("Shutting down...")

app = FastAPI(
    title="AlphaBridge",
    description="AlphaBridge - Instagram API integration using aiograpi with real-time updates",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.ENABLE_SWAGGER else None,
    redoc_url="/redoc" if settings.ENABLE_SWAGGER else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(accounts.router, prefix="/api/accounts", tags=["Accounts"])
app.include_router(instagram.router, prefix="/api/instagram", tags=["Instagram"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])

app.mount("/static", StaticFiles(directory="web/static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def root():
    from fastapi.responses import FileResponse
    return FileResponse("web/templates/index.html")

@app.websocket("/ws/{account_id}")
async def websocket_endpoint(websocket: WebSocket, account_id: str):
    await websocket.accept()
    client = await connection_manager.get_connection(account_id)
    if not client:
        await websocket.send_json({"error": "Account not connected"})
        await websocket.close()
        return
    
    try:
        while True:
            new_messages = await client.check_new_messages()
            if new_messages:
                await websocket.send_json({
                    "event": "new_messages",
                    "data": new_messages
                })
            await asyncio.sleep(3)
    except WebSocketDisconnect:
        log.info(f"WebSocket disconnected for account {account_id}")
