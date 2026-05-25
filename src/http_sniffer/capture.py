"""捕获管理模块。"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from urllib.parse import urlparse


logger = logging.getLogger(__name__)


class CaptureManager:
    """原始数据捕获管理器。"""

    def __init__(self, capture_path: Path, enabled: bool = True, advanced_config: Optional[Dict[str, Any]] = None):
        """初始化捕获管理器。
        
        Args:
            capture_path: 捕获文件保存路径
            enabled: 是否启用捕获
            advanced_config: 高级配置选项
        """
        self.enabled = enabled
        self.capture_path = capture_path.expanduser()
        self.advanced = advanced_config or {}
        
        if self.enabled:
            self.capture_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Capture enabled, path: {self.capture_path}")
    
    def capture_request(self, url: str, method: str, headers: Dict[str, str], 
                       body: Optional[str], client_id: str) -> Optional[str]:
        """捕获请求数据。
        
        Args:
            url: 请求 URL
            method: HTTP 方法
            headers: 请求头
            body: 请求体
            client_id: 客户端 ID
        
        Returns:
            捕获 ID，用于关联请求和响应
        """
        if not self.enabled:
            return None
        
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.replace(".", "_").replace(":", "_")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            capture_id = f"{timestamp}_{domain}"
            filename = self.capture_path / f"{capture_id}_request.json"
            
            # 处理请求体大小
            body_to_save = body
            if body and self.advanced.get("max_body_size"):
                max_size = self.advanced["max_body_size"]
                if len(body) > max_size:
                    body_to_save = body[:max_size] + f"\n... (truncated, total size: {len(body)} bytes)"
            
            capture_data = {
                "timestamp": datetime.now().isoformat(),
                "capture_id": capture_id,
                "type": "request",
                "metadata": {
                    "client_id": client_id,
                    "domain": parsed.netloc,
                    "path": parsed.path or "/",
                    "method": method,
                    "timestamp": datetime.now().isoformat()
                },
                "request": {
                    "method": method,
                    "url": url,
                    "headers": dict(headers),
                    "body": body_to_save if self.advanced.get("save_request_body", True) else None,
                    "body_size": len(body) if body else 0
                }
            }
            
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(capture_data, f, ensure_ascii=False, indent=2)
            
            logger.debug(f"[{client_id}] Request captured: {filename.name}")
            return capture_id
            
        except Exception as e:
            logger.warning(f"Failed to capture request: {e}")
            return None
    
    def capture_response(self, capture_id: str, status_code: int, headers: Dict[str, str],
                        body: Optional[str], client_id: str, url: str) -> None:
        """捕获响应数据。
        
        Args:
            capture_id: 捕获 ID（来自 capture_request）
            status_code: HTTP 状态码
            headers: 响应头
            body: 响应体
            client_id: 客户端 ID
            url: 请求 URL
        """
        if not self.enabled or not capture_id:
            return
        
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.replace(".", "_").replace(":", "_")
            filename = self.capture_path / f"{capture_id}_response.json"
            
            # 处理响应体大小
            body_to_save = body
            if body and self.advanced.get("max_body_size"):
                max_size = self.advanced["max_body_size"]
                if len(body) > max_size:
                    body_to_save = body[:max_size] + f"\n... (truncated, total size: {len(body)} bytes)"
            
            capture_data = {
                "timestamp": datetime.now().isoformat(),
                "capture_id": capture_id,
                "type": "response",
                "metadata": {
                    "client_id": client_id,
                    "domain": parsed.netloc,
                    "path": parsed.path or "/",
                    "status_code": status_code,
                    "timestamp": datetime.now().isoformat()
                },
                "response": {
                    "status_code": status_code,
                    "headers": dict(headers),
                    "body": body_to_save if self.advanced.get("save_response_body", True) else None,
                    "body_size": len(body) if body else 0
                }
            }
            
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(capture_data, f, ensure_ascii=False, indent=2)
            
            logger.debug(f"[{client_id}] Response captured: {filename.name}")
            
        except Exception as e:
            logger.warning(f"Failed to capture response: {e}")
