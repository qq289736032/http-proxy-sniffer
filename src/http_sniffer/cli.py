"""CLI 命令行接口。"""

import logging
import subprocess
import sys
from pathlib import Path
from typing import Optional

import click

from .config import Config
from . import cert_manager

logger = logging.getLogger(__name__)


class CLIFormatter:
    """CLI 输出格式化器。"""

    @staticmethod
    def success(message: str) -> None:
        """输出成功消息。"""
        click.secho(f"✓ {message}", fg="green")

    @staticmethod
    def error(message: str) -> None:
        """输出错误消息。"""
        click.secho(f"✗ {message}", fg="red")

    @staticmethod
    def warning(message: str) -> None:
        """输出警告消息。"""
        click.secho(f"⚠ {message}", fg="yellow")

    @staticmethod
    def info(message: str) -> None:
        """输出信息消息。"""
        click.secho(f"ℹ {message}", fg="blue")


@click.group()
def cli() -> None:
    """HTTP Proxy Sniffer - 通用 HTTPS 代理抓包工具。"""
    pass


@cli.command()
@click.option("--port", "-p", type=int, default=None, help="代理端口")
def start(port: Optional[int]) -> None:
    """启动代理。"""
    config = Config()
    
    if port is None:
        port = config.proxy_port
    
    proxy_script = Path(__file__).parent / "proxy.py"
    
    CLIFormatter.info(f"Starting proxy on http://{config.proxy_host}:{port}")
    
    try:
        subprocess.run(
            ["mitmdump", "-p", str(port), "-s", str(proxy_script)],
            check=False
        )
    except KeyboardInterrupt:
        CLIFormatter.info("Proxy stopped")
    except Exception as e:
        CLIFormatter.error(f"Failed to start proxy: {e}")
        sys.exit(1)


@cli.command()
def stop() -> None:
    """停止代理。"""
    try:
        subprocess.run(["pkill", "-f", "mitmdump"], check=False)
        CLIFormatter.success("Proxy stopped")
    except Exception as e:
        CLIFormatter.error(f"Failed to stop proxy: {e}")
        sys.exit(1)


@cli.command()
def status() -> None:
    """查看代理状态。"""
    try:
        result = subprocess.run(
            ["pgrep", "-f", "mitmdump"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            CLIFormatter.success("Proxy is running")
        else:
            CLIFormatter.warning("Proxy is not running")
    except Exception as e:
        CLIFormatter.error(f"Failed to check status: {e}")
        sys.exit(1)


@cli.command()
def install_cert() -> None:
    """安装 CA 证书。"""
    if cert_manager.cert_exists() and cert_manager.is_installed():
        CLIFormatter.success("Certificate already installed and trusted, skipping")
        return

    if not cert_manager.cert_exists():
        CLIFormatter.info("Generating certificate...")
        if not cert_manager.generate():
            CLIFormatter.error("Failed to generate certificate")
            sys.exit(1)
        CLIFormatter.success("Certificate generated")

    if cert_manager.is_installed():
        CLIFormatter.success("Certificate already in system trust store, skipping")
        return

    CLIFormatter.info("Installing certificate to system trust store...")
    if not cert_manager.install():
        CLIFormatter.error("Failed to install certificate")
        sys.exit(1)
    
    CLIFormatter.success("Certificate installed successfully")


@cli.command()
def remove_cert() -> None:
    """移除 CA 证书。"""
    CLIFormatter.info("Removing mitmproxy CA certificate...")
    
    if not cert_manager.remove():
        CLIFormatter.error("Failed to remove certificate")
        sys.exit(1)
    
    CLIFormatter.success("Certificate removed successfully")


@cli.command()
def check_cert() -> None:
    """检查 CA 证书状态。"""
    if cert_manager.cert_exists():
        CLIFormatter.success("Certificate file exists")
    else:
        CLIFormatter.warning("Certificate file not found")
    
    if cert_manager.is_installed():
        CLIFormatter.success("Certificate is installed and trusted")
    else:
        CLIFormatter.warning("Certificate is not installed or not trusted")


def main() -> None:
    """CLI 入口点。"""
    try:
        cli()
    except Exception as e:
        CLIFormatter.error(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
