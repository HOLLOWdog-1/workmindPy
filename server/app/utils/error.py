from fastapi import Request, FastAPI
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from starlette.exceptions import HTTPException as StarletteHTTPException

from .logger import logger



class AppError(Exception):

    """业务异常：在 service 层抛出，由全局处理器转成统一响应。"""

    def __init__(self, message: str, status_code: int = 400, code: str = "APP_ERROR"):
        self.message = message
        self.status_code = status_code
        self.code = code
        super().__init__(message)


def error_response (message: str, status_code: int = 400, code: str = "APP_ERROR", extra: dict | None = None) -> JSONResponse:
    body: dict = {
        "error": {
            "message": message,
            "code": code,
        } 
    }
    if extra:
        body["error"].update(extra)
    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(body),
    )


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return error_response(message=exc.message, status_code=exc.status_code, code=exc.code)



async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    if(exc.status_code == 404):
        return error_response(message="Not Found", status_code=404, code="NOT_FOUND")
    return error_response(message=exc.detail, status_code=exc.status_code, code="HTTP_EXCEPTION")


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors = jsonable_encoder(exc.errors())
    first = errors[0] if errors else {}
    loc = ".".join(str(i) for i in first.get("loc", []) if i != "body")

    message = f"{loc}: {first.get('msg', '')}" if loc else first.get("msg", "")
    return error_response(message=message, status_code=422, code="VALIDATION_ERROR", detail=errors)


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled exception", {"error": str(exc)})
    return error_response(message="Internal Server Error", status_code=500, code="INTERNAL_SERVER_ERROR")


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)