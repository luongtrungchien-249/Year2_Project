import os
import json
import threading
from app.domain.entities import AgentConfig
from app.domain.interfaces import IConfigRepository
from app.core.telemetry import logger

class AsyncJSONConfigRepository(IConfigRepository):
    """
    Async & Thread-Safe Configuration Repository using JSON storage with memory caching.
    """
    def __init__(self, file_path: str):
        self.file_path = file_path
        self._lock = threading.RLock()
        self._cached_config: AgentConfig | None = None
        self._last_mtime: float = 0.0

    async def get_config(self) -> AgentConfig:
        with self._lock:
            if os.path.exists(self.file_path):
                try:
                    mtime = os.path.getmtime(self.file_path)
                    if self._cached_config is not None and mtime <= self._last_mtime:
                        return self._cached_config

                    with open(self.file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)

                    config = AgentConfig(
                        api_key=data.get("api_key", ""),
                        base_url=data.get("base_url") or None,
                        model=data.get("model", "gpt-4o-mini"),
                        temperature=float(data.get("temperature", 0.7)),
                        max_tokens=int(data.get("max_tokens", 2000))
                    )
                    self._cached_config = config
                    self._last_mtime = mtime
                    return config
                except Exception as e:
                    logger.error(f"Failed to read config file: {e}")

            if self._cached_config is None:
                self._cached_config = AgentConfig()
            return self._cached_config

    async def save_config(self, config: AgentConfig) -> None:
        with self._lock:
            try:
                os.makedirs(os.path.dirname(os.path.abspath(self.file_path)), exist_ok=True)
                with open(self.file_path, "w", encoding="utf-8") as f:
                    json.dump(config.model_dump(), f, indent=2, ensure_ascii=False)

                self._cached_config = config
                if os.path.exists(self.file_path):
                    self._last_mtime = os.path.getmtime(self.file_path)
                logger.info(f"Agent configuration updated successfully: {config.model}")
            except Exception as e:
                logger.error(f"Failed to save config file: {e}")
                raise e
