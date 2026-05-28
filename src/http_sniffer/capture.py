"""捕获管理模块。"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


def _is_binary(headers: Dict[str, str]) -> bool:
    ct = headers.get("content-type", headers.get("Content-Type", ""))
    text_types = ("text/", "application/json", "application/xml", "application/javascript")
    return bool(ct) and not any(t in ct for t in text_types)


class CaptureManager:
    """原始数据捕获管理器。"""

    def __init__(self, capture_path: Path, enabled: bool = True, advanced_config: Optional[Dict[str, Any]] = None):
        self.enabled = enabled
        self.capture_path = capture_path.expanduser()
        self.advanced = advanced_config or {}

        if self.enabled:
            self.capture_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Capture path: {self.capture_path}")

    def _truncate(self, body: Optional[str]) -> Optional[str]:
        if not body:
            return body
        max_size = self.advanced.get("max_body_size")
        if max_size and len(body) > max_size:
            return body[:max_size] + f"\n... (truncated, total: {len(body)} bytes)"
        return body

    def capture_request(self, url: str, method: str, headers: Dict[str, str],
                        body: Optional[str], client_id: str) -> Optional[str]:
        if not self.enabled:
            return None

        try:
            parsed = urlparse(url)
            domain = parsed.netloc.replace(".", "_").replace(":", "_")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            capture_id = f"{timestamp}_{domain}"
            filename = self.capture_path / f"{capture_id}_request.json"

            save_body = self.advanced.get("save_request_body", True)
            if _is_binary(headers):
                body_to_save = "(binary content omitted)"
            elif save_body:
                body_to_save = self._truncate(body)
            else:
                body_to_save = None

            data = {
                "timestamp": datetime.now().isoformat(),
                "capture_id": capture_id,
                "type": "request",
                "metadata": {
                    "client_id": client_id,
                    "domain": parsed.netloc,
                    "path": parsed.path or "/",
                    "method": method,
                },
                "request": {
                    "method": method,
                    "url": url,
                    "headers": dict(headers),
                    "body": body_to_save,
                    "body_size": len(body) if body else 0,
                },
            }

            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.debug(f"[{client_id}] Request captured: {filename.name}")
            return capture_id

        except Exception as e:
            logger.warning(f"Failed to capture request: {e}")
            return None

    def capture_response(self, capture_id: str, status_code: int, headers: Dict[str, str],
                         body: Optional[str], client_id: str, url: str) -> None:
        if not self.enabled or not capture_id:
            return

        try:
            parsed = urlparse(url)
            filename = self.capture_path / f"{capture_id}_response.json"

            save_body = self.advanced.get("save_response_body", True)
            if _is_binary(headers):
                body_to_save = "(binary content omitted)"
            elif save_body:
                body_to_save = self._truncate(body)
            else:
                body_to_save = None

            data = {
                "timestamp": datetime.now().isoformat(),
                "capture_id": capture_id,
                "type": "response",
                "metadata": {
                    "client_id": client_id,
                    "domain": parsed.netloc,
                    "path": parsed.path or "/",
                    "status_code": status_code,
                },
                "response": {
                    "status_code": status_code,
                    "headers": dict(headers),
                    "body": body_to_save,
                    "body_size": len(body) if body else 0,
                },
            }

            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.debug(f"[{client_id}] Response captured: {filename.name}")

        except Exception as e:
            logger.warning(f"Failed to capture response: {e}")
