"""Timing utilities for profiling scripts and pipelines."""

from __future__ import annotations

import time
from contextlib import contextmanager
from functools import wraps

from app.utils.logging import get_logger

log = get_logger(__name__)


@contextmanager
def timer(label: str = ""):
    """Context manager that logs elapsed time."""
    start = time.perf_counter()
    yield
    elapsed = time.perf_counter() - start
    tag = f" [{label}]" if label else ""
    log.info(f"Done{tag} in {elapsed:.2f}s")


def timed(func):
    """Decorator that logs function execution time."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        with timer(func.__name__):
            return func(*args, **kwargs)

    return wrapper
