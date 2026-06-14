import os
import json
import logging
import threading
from domain.entities import AgentConfig
from domain.interfaces import IConfigRepository

logger = logging.getLogger("ConfigRepoAdapter")

class JSONConfigRepository(IConfigRepository):
    """
    Interface Adapter: Implements IConfigRepository storing config parameters in a local JSON file.
    Optimized with Thread-Safety (RLock) and In-Memory Caching (based on file mtime check).
    """
    def __init__(self, file_path: str):
        self.file_path = file_path
        self._lock = threading.RLock()
        self._cached_config = None
        self._last_mtime = 0.0

    def get_config(self) -> AgentConfig:
        """
        Retrieves config. Thread-safe and returns cached memory object if the file has not changed.
        """
        with self._lock:
            if os.path.exists(self.file_path):
                try:
                    # Get last modification time to check if cache is stale
                    mtime = os.path.getmtime(self.file_path)
                    if self._cached_config is not None and mtime <= self._last_mtime:
                        return self._cached_config

                    # Read from file if stale or not cached
                    with open(self.file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    config = AgentConfig(
                        api_key=data.get("api_key", ""),
                        base_url=data.get("base_url", "http://localhost:11434/v1"),
                        model=data.get("model", "qwen2.5:7b"),
                        temperature=float(data.get("temperature", 0.7)),
                        max_tokens=int(data.get("max_tokens", 1500))
                    )
                    
                    self._cached_config = config
                    self._last_mtime = mtime
                    return config
                    
                except json.JSONDecodeError as e:
                    logger.error(f"Config JSON corrupted: {e}. Falling back to default.")
                except Exception as e:
                    logger.error(f"Error loading config file: {e}")
            
            # Default config fallback if file doesn't exist or read fails
            if self._cached_config is None:
                self._cached_config = AgentConfig(
                    api_key="",
                    base_url="http://localhost:11434/v1",
                    model="qwen2.5:7b",
                    temperature=0.7,
                    max_tokens=1500
                )
            return self._cached_config

    def save_config(self, config: AgentConfig) -> None:
        """
        Saves configuration to disk thread-safely and updates in-memory cache.
        """
        with self._lock:
            try:
                data = config.to_dict()
                with open(self.file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)
                
                # Update cache
                self._cached_config = config
                if os.path.exists(self.file_path):
                    self._last_mtime = os.path.getmtime(self.file_path)
                    
            except Exception as e:
                logger.error(f"Error saving config file: {e}")
                raise e

        
