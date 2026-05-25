#!/usr/bin/env python3
"""代理管理工具 - 一键设置和恢复系统代理。"""

import os
import sys
import subprocess
import json
from pathlib import Path
from typing import Optional, Dict, Any


class ProxyManager:
    """系统代理管理器。"""

    CONFIG_DIR = Path.home() / ".http-sniffer"
    CONFIG_FILE = CONFIG_DIR / "proxy_config.json"
    PROXY_HOST = "127.0.0.1"
    PROXY_PORT = 8888

    def __init__(self):
        """初始化代理管理器。"""
        self.config_dir = self.CONFIG_DIR
        self.config_file = self.CONFIG_FILE
        self.config_dir.mkdir(parents=True, exist_ok=True)

    def get_system(self) -> str:
        """获取操作系统类型。"""
        if sys.platform == "darwin":
            return "macos"
        elif sys.platform == "linux":
            return "linux"
        elif sys.platform == "win32":
            return "windows"
        else:
            return "unknown"

    def get_wifi_network(self) -> Optional[str]:
        """获取当前 Wi-Fi 网络名称（macOS）。"""
        try:
            result = subprocess.run(
                ["networksetup", "-listallnetworkservices"],
                capture_output=True,
                text=True,
                check=True
            )
            for line in result.stdout.split("\n"):
                if "Wi-Fi" in line or "AirPort" in line:
                    return line.strip()
        except Exception as e:
            print(f"❌ 获取 Wi-Fi 网络失败: {e}")
        return None

    def save_config(self, config: Dict[str, Any]) -> None:
        """保存配置。"""
        try:
            with open(self.config_file, "w") as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"❌ 保存配置失败: {e}")

    def load_config(self) -> Dict[str, Any]:
        """加载配置。"""
        try:
            if self.config_file.exists():
                with open(self.config_file, "r") as f:
                    return json.load(f)
        except Exception as e:
            print(f"⚠️  加载配置失败: {e}")
        return {}

    def enable_proxy_macos(self) -> bool:
        """在 macOS 上启用代理。"""
        print("🔧 在 macOS 上设置代理...")

        wifi_network = self.get_wifi_network()
        if not wifi_network:
            print("❌ 未找到 Wi-Fi 网络")
            return False

        print(f"📡 Wi-Fi 网络: {wifi_network}")

        try:
            # 设置 HTTP 代理
            subprocess.run(
                ["sudo", "networksetup", "-setwebproxy", wifi_network, 
                 self.PROXY_HOST, str(self.PROXY_PORT)],
                check=True,
                capture_output=True
            )

            # 设置 HTTPS 代理
            subprocess.run(
                ["sudo", "networksetup", "-setsecurewebproxy", wifi_network,
                 self.PROXY_HOST, str(self.PROXY_PORT)],
                check=True,
                capture_output=True
            )

            # 保存配置
            self.save_config({
                "system": "macos",
                "wifi_network": wifi_network,
                "proxy_host": self.PROXY_HOST,
                "proxy_port": self.PROXY_PORT
            })

            print(f"✅ 代理已启用")
            print(f"   HTTP 代理: {self.PROXY_HOST}:{self.PROXY_PORT}")
            print(f"   HTTPS 代理: {self.PROXY_HOST}:{self.PROXY_PORT}")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ 设置代理失败: {e}")
            return False
        except Exception as e:
            print(f"❌ 错误: {e}")
            return False

    def disable_proxy_macos(self) -> bool:
        """在 macOS 上禁用代理。"""
        print("🔧 在 macOS 上移除代理...")

        config = self.load_config()
        wifi_network = config.get("wifi_network")

        if not wifi_network:
            wifi_network = self.get_wifi_network()

        if not wifi_network:
            print("❌ 未找到 Wi-Fi 网络")
            return False

        print(f"📡 Wi-Fi 网络: {wifi_network}")

        try:
            # 禁用 HTTP 代理
            subprocess.run(
                ["sudo", "networksetup", "-setwebproxystate", wifi_network, "off"],
                check=True,
                capture_output=True
            )

            # 禁用 HTTPS 代理
            subprocess.run(
                ["sudo", "networksetup", "-setsecurewebproxystate", wifi_network, "off"],
                check=True,
                capture_output=True
            )

            # 清除配置
            if self.config_file.exists():
                self.config_file.unlink()

            print("✅ 代理已禁用")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ 移除代理失败: {e}")
            return False
        except Exception as e:
            print(f"❌ 错误: {e}")
            return False

    def enable_proxy_linux(self) -> bool:
        """在 Linux 上启用代理。"""
        print("🔧 在 Linux 上设置代理...")
        print("⚠️  Linux 需要手动设置系统代理或使用浏览器扩展")
        print(f"   HTTP 代理: {self.PROXY_HOST}:{self.PROXY_PORT}")
        print(f"   HTTPS 代理: {self.PROXY_HOST}:{self.PROXY_PORT}")
        return True

    def disable_proxy_linux(self) -> bool:
        """在 Linux 上禁用代理。"""
        print("🔧 在 Linux 上移除代理...")
        print("⚠️  请手动在系统设置中移除代理")
        return True

    def enable_proxy_windows(self) -> bool:
        """在 Windows 上启用代理。"""
        print("🔧 在 Windows 上设置代理...")
        print("⚠️  Windows 需要手动设置系统代理或使用浏览器扩展")
        print(f"   HTTP 代理: {self.PROXY_HOST}:{self.PROXY_PORT}")
        print(f"   HTTPS 代理: {self.PROXY_HOST}:{self.PROXY_PORT}")
        return True

    def disable_proxy_windows(self) -> bool:
        """在 Windows 上禁用代理。"""
        print("🔧 在 Windows 上移除代理...")
        print("⚠️  请手动在系统设置中移除代理")
        return True

    def enable_proxy(self) -> bool:
        """启用代理。"""
        system = self.get_system()

        if system == "macos":
            return self.enable_proxy_macos()
        elif system == "linux":
            return self.enable_proxy_linux()
        elif system == "windows":
            return self.enable_proxy_windows()
        else:
            print(f"❌ 不支持的操作系统: {system}")
            return False

    def disable_proxy(self) -> bool:
        """禁用代理。"""
        system = self.get_system()

        if system == "macos":
            return self.disable_proxy_macos()
        elif system == "linux":
            return self.disable_proxy_linux()
        elif system == "windows":
            return self.disable_proxy_windows()
        else:
            print(f"❌ 不支持的操作系统: {system}")
            return False

    def status(self) -> None:
        """显示代理状态。"""
        config = self.load_config()

        if config:
            print("✅ 代理已启用")
            print(f"   系统: {config.get('system')}")
            print(f"   主机: {config.get('proxy_host')}")
            print(f"   端口: {config.get('proxy_port')}")
            if config.get('wifi_network'):
                print(f"   Wi-Fi: {config.get('wifi_network')}")
        else:
            print("❌ 代理未启用")


def main():
    """主函数。"""
    import argparse

    parser = argparse.ArgumentParser(
        description="HTTP Proxy Sniffer - 代理管理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python proxy_manager.py enable    # 启用代理
  python proxy_manager.py disable   # 禁用代理
  python proxy_manager.py status    # 显示状态
        """
    )

    parser.add_argument(
        "action",
        choices=["enable", "disable", "status"],
        help="操作: enable(启用), disable(禁用), status(状态)"
    )

    args = parser.parse_args()

    manager = ProxyManager()

    if args.action == "enable":
        success = manager.enable_proxy()
        sys.exit(0 if success else 1)

    elif args.action == "disable":
        success = manager.disable_proxy()
        sys.exit(0 if success else 1)

    elif args.action == "status":
        manager.status()
        sys.exit(0)


if __name__ == "__main__":
    main()
