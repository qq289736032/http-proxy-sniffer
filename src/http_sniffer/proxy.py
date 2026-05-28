"""mitmproxy 代理脚本 - 核心拦截逻辑。"""

import logging
from pathlib import Path

from mitmproxy import http

from http_sniffer.config import Config
from http_sniffer.capture import CaptureManager
from http_sniffer.filter import FilterEngine

logger = logging.getLogger(__name__)

_DEFAULT_CONFIG = Path(__file__).parent.parent.parent / "config.yaml"


def _setup_logging(config: Config) -> None:
    log_level = getattr(logging, config.log_level.upper(), logging.INFO)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        force=True,
    )
    for module_name, module_level in config.log_modules.items():
        lvl = getattr(logging, module_level.upper(), None)
        if lvl:
            logging.getLogger(f"http_sniffer.{module_name}").setLevel(lvl)


class SnifferAddon:
    """HTTP 代理抓包 mitmproxy addon。"""

    def __init__(self):
        config = Config(_DEFAULT_CONFIG)
        _setup_logging(config)

        self.filter_engine = FilterEngine(config.filters)
        self.capture_manager = CaptureManager(
            config.capture_path,
            enabled=config.capture_enabled,
            advanced_config=config.advanced,
        )

        logger.info(f"Proxy: http://{config.proxy_host}:{config.proxy_port}")
        logger.info(f"Capture: {'enabled' if config.capture_enabled else 'disabled'}")

    def request(self, flow: http.HTTPFlow) -> None:
        url = flow.request.pretty_url
        method = flow.request.method
        client_id = (
            f"{flow.client_conn.peername[0]}:{flow.client_conn.peername[1]}"
            if flow.client_conn.peername else "unknown"
        )

        if not self.filter_engine.should_capture(url, method):
            return

        logger.info(f"[{client_id}] {method} {url}")

        try:
            body = flow.request.get_text(strict=False)
            capture_id = self.capture_manager.capture_request(
                url=url,
                method=method,
                headers=dict(flow.request.headers),
                body=body,
                client_id=client_id,
            )
            flow.metadata["capture_id"] = capture_id
            flow.metadata["client_id"] = client_id
        except Exception as e:
            logger.error(f"[{client_id}] Capture request error: {e}")

    def response(self, flow: http.HTTPFlow) -> None:
        capture_id = flow.metadata.get("capture_id")
        if not capture_id:
            return

        client_id = flow.metadata.get("client_id", "unknown")

        try:
            body = flow.response.get_text(strict=False)
            self.capture_manager.capture_response(
                capture_id=capture_id,
                status_code=flow.response.status_code,
                headers=dict(flow.response.headers),
                body=body,
                client_id=client_id,
                url=flow.request.pretty_url,
            )
            logger.info(f"[{client_id}] Response: {flow.response.status_code}")
        except Exception as e:
            logger.error(f"[{client_id}] Capture response error: {e}")


addons = [SnifferAddon()]
