import time
import logging
from typing import Dict, Any, Optional

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
)
logger = logging.getLogger("AIAgentPlatform")

class ExecutionSpan:
    """
    AI Observability Context: Tracks latency, token metrics, and execution steps.
    Ready for OpenTelemetry / Langfuse integration.
    """
    def __init__(self, trace_name: str, metadata: Optional[Dict[str, Any]] = None):
        self.trace_name = trace_name
        self.metadata = metadata or {}
        self.start_time: float = 0.0
        self.end_time: float = 0.0
        self.duration_ms: float = 0.0

    def __enter__(self):
        self.start_time = time.perf_counter()
        logger.info(f"⚡ [SPAN START] {self.trace_name} - Meta: {self.metadata}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.perf_counter()
        self.duration_ms = (self.end_time - self.start_time) * 1000.0
        if exc_type:
            logger.error(f"❌ [SPAN ERROR] {self.trace_name} failed in {self.duration_ms:.2f}ms: {exc_val}")
        else:
            logger.info(f"✅ [SPAN END] {self.trace_name} completed in {self.duration_ms:.2f}ms")
