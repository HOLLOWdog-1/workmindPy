import time
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.session import get_db

router = APIRouter(tags=["Health"])

_START = time.monotonic()

@router.get('/health/live')
async def live() -> dict:
    """健康检查：存活性（Liveness）"""
    return {"status": "ok", "uptime": time.monotonic() - _START}

@router.get('/health')
async def health(db: AsyncSession = Depends(get_db)) -> dict:
    """就绪检查：顺带探活数据库。"""
    await db.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "uptime": int(time.monotonic() - _START),
        "version": "1.0.0",
        "db": "ok"
    }