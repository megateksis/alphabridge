from loguru import logger as loguru_logger
from app.config import settings
import sys
import json
from datetime import datetime

def setup_logger():
    loguru_logger.remove()
    loguru_logger.add(
        sys.stdout,
        level=settings.LOG_LEVEL,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
    )
    loguru_logger.add(
        f"{settings.LOGS_DIR}/app.log",
        rotation="100 MB",
        retention="30 days",
        level=settings.LOG_LEVEL,
        serialize=True
    )
    return loguru_logger

log = setup_logger()

async def log_event(db, account_id, level, event, message, metadata=None):
    from app.database.models import Log
    try:
        log_entry = Log(
            account_id=account_id,
            level=level,
            event=event,
            message=message,
            metadata=metadata or {}
        )
        db.add(log_entry)
        await db.flush()
    except Exception as e:
        log.error(f"Failed to log event: {e}")
