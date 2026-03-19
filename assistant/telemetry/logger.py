from __future__ import annotations

from contextlib import contextmanager
import json
import logging
import time
from typing import Iterator


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    fmt = logging.Formatter("%(asctime)s | %(name)s | %(levelname)s | %(message)s")
    handler.setFormatter(fmt)
    logger.addHandler(handler)
    return logger


def log_event(logger: logging.Logger, event: str, **payload) -> None:
    logger.info("event=%s payload=%s", event, json.dumps(payload, default=str, ensure_ascii=False))


@contextmanager
def span(logger: logging.Logger, span_name: str, **payload) -> Iterator[None]:
    start = time.perf_counter()
    log_event(logger, f"{span_name}.start", **payload)
    try:
        yield
    finally:
        elapsed_ms = (time.perf_counter() - start) * 1000
        log_event(logger, f"{span_name}.end", elapsed_ms=round(elapsed_ms, 2), **payload)
