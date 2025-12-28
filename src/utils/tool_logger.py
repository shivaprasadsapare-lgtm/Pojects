import json
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
from functools import wraps
import traceback
import time
from typing import Any, Callable
import os


class ToolExecutionLogger:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._initialized = True

        log_dir = "logs"
        os.makedirs(log_dir, exist_ok=True)

        self.logger = logging.getLogger("tool_execution")
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            handler = RotatingFileHandler(
                os.path.join(log_dir, "tool_execution.log"),
                maxBytes=10 * 1024 * 1024,
                backupCount=5,
                encoding='utf-8'
            )
            handler.setFormatter(logging.Formatter('%(message)s'))
            self.logger.addHandler(handler)

    def log_execution(self, tool_name: str, status: str, duration_ms: float,
                     inputs: dict = None, output: Any = None, error: str = None):
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "tool_name": tool_name,
            "status": status,
            "duration_ms": round(duration_ms, 2),
            "inputs": inputs or {},
            "output": self._serialize(output),
            "error": error
        }

        self.logger.info(json.dumps(log_entry, ensure_ascii=False, default=str))

    def _serialize(self, obj: Any) -> Any:
        if obj is None:
            return None

        try:
            json.dumps(obj)
            return obj
        except (TypeError, ValueError):
            return str(obj)


_logger = ToolExecutionLogger()


def log_tool(func: Callable) -> Callable:
    @wraps(func)
    def wrapper(*args, **kwargs):
        tool_name = func.__name__

        inputs = {
            "args": [_logger._serialize(arg) for arg in args],
            "kwargs": {k: _logger._serialize(v) for k, v in kwargs.items()}
        }

        start_time = time.time()
        status = "success"
        output = None
        error = None

        try:
            output = func(*args, **kwargs)
            return output
        except Exception as e:
            status = "failed"
            error = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
            raise
        finally:
            duration_ms = (time.time() - start_time) * 1000
            _logger.log_execution(
                tool_name=tool_name,
                status=status,
                duration_ms=duration_ms,
                inputs=inputs,
                output=output,
                error=error
            )

    return wrapper
