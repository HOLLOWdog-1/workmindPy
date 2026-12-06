from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from ..config import settings

engine = create_async_engine(settings.DATABASE_URL, pool_size = 10, max_overflow = 20, pool_pre_ping = True, echo = False)

SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI 依赖：每个请求一个会话，请求结束自动关闭。"""

    async with SessionLocal() as session:
        yield session