"""HTTP Proxy Sniffer - 通用 HTTPS 代理抓包工具。

一个基于 mitmproxy 的通用代理，用于拦截、记录和分析 HTTP/HTTPS 流量。
"""

__version__ = "0.1.0"
__author__ = "Jisen"
__license__ = "MIT"

from .config import Config
from .capture import CaptureManager
from .filter import FilterEngine

__all__ = ["Config", "CaptureManager", "FilterEngine"]
