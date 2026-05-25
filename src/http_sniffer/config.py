"""配置管理模块。"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Any
import yaml


class Config:
    """配置管理器。"""

    def __init__(self, config_path: Optional[Path] = None):
        """初始化配置。
        
        Args:
            config_path: 配置文件路径，如果不指定则使用默认路径
        """
        if config_path is None:
            config_path = Path.home() / ".http-sniffer" / "config.yaml"
            if not config_path.exists():
                config_path = Path(__file__).parent.parent.parent / "config.yaml"
        
        self.config_path = config_path
        self._config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件。"""
        if not self.config_path.exists():
            return self._default_config()
        
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f) or {}
                return self._merge_with_defaults(config)
        except Exception as e:
            print(f"Warning: Failed to load config {self.config_path}: {e}")
            return self._default_config()
    
    def _default_config(self) -> Dict[str, Any]:
        """返回默认配置。"""
        return {
            "proxy": {
                "host": "127.0.0.1",
                "port": 8888,
            },
            "capture": {
                "enabled": True,
                "path": "~/.http-sniffer/captures/",
                "filters": {
                    "domains": [],
                    "paths": [],
                    "methods": ["POST", "GET"],
                    "exclude_domains": [],
                    "exclude_paths": [],
                    "exclude_methods": [],
                }
            },
            "logging": {
                "level": "INFO",
                "detail_level": 1,
                "modules": {},
            },
            "advanced": {
                "save_request_body": True,
                "save_response_body": True,
                "max_body_size": 10485760,  # 10MB
                "save_binary": False,
                "compress_captures": False,
            }
        }
    
    def _merge_with_defaults(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """将配置与默认值合并。"""
        defaults = self._default_config()
        
        def merge_dict(base: Dict, override: Dict) -> Dict:
            result = base.copy()
            for key, value in override.items():
                if isinstance(value, dict) and key in result:
                    result[key] = merge_dict(result[key], value)
                else:
                    result[key] = value
            return result
        
        return merge_dict(defaults, config)
    
    @property
    def proxy_host(self) -> str:
        """代理主机。"""
        return self._config["proxy"]["host"]
    
    @property
    def proxy_port(self) -> int:
        """代理端口。"""
        return self._config["proxy"]["port"]
    
    @property
    def capture_enabled(self) -> bool:
        """是否启用捕获。"""
        return self._config["capture"]["enabled"]
    
    @property
    def capture_path(self) -> Path:
        """捕获文件保存路径。"""
        path_str = self._config["capture"]["path"]
        return Path(path_str).expanduser()
    
    @property
    def filters(self) -> Dict[str, List[str]]:
        """过滤规则。"""
        return self._config["capture"]["filters"]
    
    @property
    def log_level(self) -> str:
        """日志级别。"""
        return self._config["logging"]["level"]
    
    @property
    def log_detail_level(self) -> int:
        """日志详细级别。"""
        return self._config["logging"]["detail_level"]
    
    @property
    def log_modules(self) -> Dict[str, str]:
        """模块日志级别。"""
        return self._config["logging"]["modules"]
    
    @property
    def advanced(self) -> Dict[str, Any]:
        """高级选项。"""
        return self._config["advanced"]
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值。"""
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default
