import json
import sys
from datetime import datetime, timezone

from ..config import settings

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

_COLORS = {"info": "\x1b[36m", "warn": "\x1b[33m", "error": "\x1b[31m", "debug": "\x1b[90m"}
_RESET = "\x1b[0m"


def log(level: str, msg: str, ctx:dict | None = None) -> None:
    entry = {
        'time': datetime.now(timezone.utc).isoformat(),
        'level': level,
        'msg': msg,
        **(ctx or {}),
    }

    if settings.is_prod:
        sys.stdout.write(json.dumps(entry, ensure_ascii=False) + "\n")
        sys.stdout.flush()
        return  

    color = _COLORS.get(level, "")
    
    time_str = entry['time'][11:19]  
    
    ctx_str = " " + json.dumps(ctx, ensure_ascii=False) if ctx else ""
    sys.stdout.write(f"{color}[{time_str}] {level.upper()}: {msg}{ctx_str}{_RESET}\n")
    sys.stdout.flush()


class Logger:
    def info(self, msg: str, ctx: dict | None = None) -> None:
        log("info", msg, ctx)

    def warn(self, msg: str, ctx: dict | None = None) -> None:
        log("warn", msg, ctx)

    def error(self, msg: str, ctx: dict | None = None) -> None:
        log("error", msg, ctx)

    def debug(self, msg: str, ctx: dict | None = None) -> None:
        log("debug", msg, ctx)


logger = Logger()