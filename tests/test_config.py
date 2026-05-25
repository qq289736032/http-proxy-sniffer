"""配置管理测试。"""

import pytest
from pathlib import Path
from http_sniffer.config import Config


class TestConfig:
    """配置管理测试。"""

    def test_default_config(self):
        """测试默认配置。"""
        config = Config(Path("/nonexistent/config.yaml"))
        
        assert config.proxy_host == "127.0.0.1"
        assert config.proxy_port == 8888
        assert config.capture_enabled is True
        assert config.log_level == "INFO"

    def test_config_get(self):
        """测试配置获取。"""
        config = Config(Path("/nonexistent/config.yaml"))
        
        assert config.get("proxy.host") == "127.0.0.1"
        assert config.get("proxy.port") == 8888
        assert config.get("capture.enabled") is True
        assert config.get("nonexistent.key", "default") == "default"
