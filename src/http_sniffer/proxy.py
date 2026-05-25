"""mitmproxy 代理脚本 - 核心拦截逻辑。

用法: mitmdump -s proxy.py --listen-port 8888
"""

import json
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Any

import yaml
from mitmproxy import http

# 确保 src 目录在 sys.path 中
_SRC_DIR = Path(__file__).resolve().parent.parent
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from http_sniffer.config import Config
from http_sniffer.capture import CaptureManager
from http_sniffer.filter import FilterEngine

logger = logging.getLogger(__name__)

# 默认配置文件路径
_DEFAULT_CONFIG = Path(__file__).parent.parent.parent / "config.yaml"


def _setup_logging(config: Config) -> None:
    """根据配置设置日志。"""
    log_level_str = config.log_level.upper()
    
    try:
        log_level = getattr(logging, log_level_str)
    except AttributeError:
        log_level = logging.INFO
    
    log_format = "%(asctime)s [%(name)s] %(levelname)s: %(message)s"
    
    # 清除现有处理器
    logging.getLogger().handlers.clear()
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(logging.Formatter(log_format))
    
    # 创建根 logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(console_handler)
    
    # 设置模块特定日志级别
    for module_name, module_level in config.log_modules.items():
        try:
            module_logger = logging.getLogger(f"http_sniffer.{module_name}")
            module_logger.setLevel(getattr(logging, module_level.upper()))
        except AttributeError:
            logger.warning(f"Invalid log level '{module_level}' for module '{module_name}'")
    
    logger.info(f"Logging configured: level={logging.getLevelName(log_level)}")


class SnifferAddon:
    """HTTP 代理抓包 mitmproxy addon。"""

    def __init__(self):
        """初始化代理。"""
        config = Config(_DEFAULT_CONFIG)
        
        # 设置日志
        _setup_logging(config)
        
        self.config = config
        self.capture_manager = CaptureManager(
            config.capture_path,
            enabled=config.capture_enabled,
            advanced_config=config.advanced
        )
        self.filter_engine = FilterEngine(config.filters)
        
        logger.info(f"SnifferAddon initialized")
        logger.info(f"Proxy: http://{config.proxy_host}:{config.proxy_port}")
        logger.info(f"Capture: {'enabled' if config.capture_enabled else 'disabled'}")
    
    def request(self, flow: http.HTTPFlow) -> None:
        """请求拦截处理。"""
        url = flow.request.pretty_url
        method = flow.request.method
        
        # 获取客户端 ID
        client_id = f"{flow.client_conn.peername[0]}:{flow.client_conn.peername[1]}" \
            if flow.client_conn.peername else "unknown"
        
        # 检查是否应该捕获
        if not self.filter_engine.should_capture(url, method):
            logger.debug(f"[{client_id}] Passthrough: {method} {url}")
            return
        
        logger.info(f"[{client_id}] Intercepting: {method} {url}")
        
        try:
            # 捕获请求
            capture_id = self.capture_manager.capture_request(
                url=url,
                method=method,
                headers=dict(flow.request.headers),
                body=flow.request.text,
                client_id=client_id
            )
            
            # 存储 capture_id 以便在响应时使用
            flow.metadata["capture_id"] = capture_id
            flow.metadata["client_id"] = client_id
            
        except Exception as e:
            logger.error(f"[{client_id}] Error capturing request: {e}", exc_info=True)
    
    def response(self, flow: http.HTTPFlow) -> None:
        """响应拦截处理。"""
        capture_id = flow.metadata.get("capture_id")
        client_id = flow.metadata.get("client_id", "unknown")
        
        if not capture_id:
            return
        
        try:
            # 捕获响应
            self.capture_manager.capture_response(
                capture_id=capture_id,
                status_code=flow.response.status_code,
                headers=dict(flow.response.headers),
                body=flow.response.text,
                client_id=client_id,
                url=flow.request.pretty_url
            )
            
            logger.info(f"[{client_id}] Response captured: {flow.response.status_code}")
            
        except Exception as e:
            logger.error(f"[{client_id}] Error capturing response: {e}", exc_info=True)


# mitmproxy addon 实例
addons = [SnifferAddon()]
