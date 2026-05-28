"""配置管理模块。"""

from pathlib import Path
from typing import Dict, List, Any, Optional
import yaml


class Config:
    """配置管理器。"""

    def __init__(self, config_path: Optional[Path] = None):
        if config_path is None:
            config_path = Path.home() / ".http-sniffer" / "config.yaml"
            if not config_path.exists():
                config_path = Path(__file__).parent.parent.parent / "config.yaml"

        self.config_path = config_path
        self._config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            return self._default_config()
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f) or {}
                return self._merge_with_defaults(config)
        except Exception:
            return self._default_config()

    def _default_config(self) -> Dict[str, Any]:
        return {
            "proxy": {"host": "127.0.0.1", "port": 8888},
            "capture": {
                "enabled": True,
                "path": "~/.http-sniffer/captures/",
                "filters": {
                    "domains": [],
                    "paths": [],
                    "methods": [],
                    "exclude_domains": [],
                    "exclude_paths": [],
                },
            },
            "logging": {"level": "INFO", "modules": {}},
            "advanced": {
                "save_request_body": True,
                "save_response_body": True,
                "max_body_size": 10485760,
            },
        }

    def _merge_with_defaults(self, config: Dict[str, Any]) -> Dict[str, Any]:
        defaults = self._default_config()

        def merge(base: Dict, override: Dict) -> Dict:
            result = base.copy()
            for key, value in override.items():
                if isinstance(value, dict) and key in result and isinstance(result[key], dict):
                    result[key] = merge(result[key], value)
                else:
                    result[key] = value
            return result

        return merge(defaults, config)

    @property
    def proxy_host(self) -> str:
        return self._config["proxy"]["host"]

    @property
    def proxy_port(self) -> int:
        return self._config["proxy"]["port"]

    @property
    def capture_enabled(self) -> bool:
        return self._config["capture"]["enabled"]

    @property
    def capture_path(self) -> Path:
        return Path(self._config["capture"]["path"]).expanduser()

    @property
    def filters(self) -> Dict[str, List[str]]:
        return self._config["capture"]["filters"]

    @property
    def log_level(self) -> str:
        return self._config["logging"]["level"]

    @property
    def log_modules(self) -> Dict[str, str]:
        return self._config["logging"]["modules"]

    @property
    def advanced(self) -> Dict[str, Any]:
        return self._config["advanced"]

    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default
