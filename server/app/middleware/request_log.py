import time
import uuid

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Receive, Scope, Send

from ..utils.logger import logger

class RequestLogMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        trace_id = ""
        for key,value in scope.get("headers", []):
            if key == b"x-trace-id":
                trace_id = value.decode("utf-8")
                break

        trace_id = trace_id or str(uuid.uuid4())

        scope.setdefault("state", {})["trace_id"] = trace_id

        start = time.perf_counter()
        status_code = 500

        async def send_wrapper(message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
                headers = MutableHeaders(scope=message)
                headers["x-trace-id"] = trace_id
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            method = scope.get("method", "?")
            path = scope.get("path", "?")
            level = "error" if status_code >= 500 else "warn" if status_code >= 400 else "info"
            getattr(logger, level)(f"{method} {path} - {status_code} - {duration_ms}ms", {"trace_id": trace_id})