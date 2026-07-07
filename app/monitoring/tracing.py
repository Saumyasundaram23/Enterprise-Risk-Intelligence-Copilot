import logging
import time
from functools import wraps
from contextlib import contextmanager

from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, REGISTRY

from app.config import get_settings

REQUEST_COUNT = Counter(
    "risk_copilot_requests_total",
    "Total API requests",
    ["endpoint", "status"],
    registry=REGISTRY,
)

REQUEST_LATENCY = Histogram(
    "risk_copilot_request_latency_seconds",
    "Request latency in seconds",
    ["endpoint"],
    buckets=[0.1, 0.25, 0.5, 1.0, 1.8, 2.5, 5.0, 10.0],
    registry=REGISTRY,
)

CHUNKS_RETRIEVED = Histogram(
    "risk_copilot_chunks_retrieved",
    "Number of chunks retrieved per query",
    buckets=[1, 3, 5, 10, 25, 50],
    registry=REGISTRY,
)

ANSWER_CONFIDENCE = Gauge(
    "risk_copilot_answer_confidence",
    "Confidence score of latest answer",
    registry=REGISTRY,
)

logger = logging.getLogger("risk-copilot")


def setup_tracing(settings):
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    logger.info("Tracing initialized")


def trace_endpoint(endpoint: str):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                result = await func(*args, **kwargs)
                REQUEST_COUNT.labels(endpoint=endpoint, status="success").inc()
                return result
            except Exception:
                REQUEST_COUNT.labels(endpoint=endpoint, status="error").inc()
                raise
            finally:
                REQUEST_LATENCY.labels(endpoint=endpoint).observe(
                    time.perf_counter() - start
                )
        return wrapper
    return decorator


@contextmanager
def trace_operation(name: str):
    start = time.perf_counter()
    logger.info(f"Operation started: {name}")
    try:
        yield
    finally:
        elapsed = time.perf_counter() - start
        logger.info(f"Operation completed: {name} ({elapsed:.3f}s)")
