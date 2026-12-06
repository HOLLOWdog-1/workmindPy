import asyncio
import sys

from contextlib import asynccontextmanager

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from .config import settings
from .db.session import engine
from .middleware.request_log import RequestLogMiddleware
from .routers.health import router as health_router
from .utils.error import register_exception_handlers
from .utils.logger import  logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info('workmind已经启动', {"port": settings.PORT, "env": 
    settings.APP_ENV})

    yield
    await engine.dispose()

app = FastAPI(
    title = 'WROKMIND SERVER',
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if not settings.is_prod else None,
    redoc_url=None
) 

app.add_middleware(GZipMiddleware, minimum_size=1024)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.add_middleware(RequestLogMiddleware)

register_exception_handlers(app)

app.include_router(health_router)

if __name__ == '__main__':
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.PORT, reload=True)