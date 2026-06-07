from __future__ import annotations

import time
from contextlib import contextmanager


@contextmanager
def profile_latency(bucket: list[float]) -> None:
    start = time.perf_counter()
    try:
        yield
    finally:
        bucket.append(time.perf_counter() - start)
