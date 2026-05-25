"""证书管理模块。"""

import subprocess
import logging
import platform
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class CertManager:
    """mitmproxy CA 证书管理器。"""

    CERT_PATH = Path.home() / ".mitmproxy" / "mitmproxy-ca-cert.pem"
    KEY_PATH = Path.home() / ".mitmproxy" / "mitmproxy-ca.pem"

    @staticmethod
    def cert_exists() -> bool:
        """检查证书是否存在。"""
        return CertManager.CERT_PATH.exists()

    @staticmethod
    def is_installed() -> bool:
        """检查证书是否已安装到系统信任存储。"""
        system = platform.system()
        
        if system == "Darwin":  # macOS
            try:
                result = subprocess.run(
                    ["security", "find-certificate", "-c", "mitmproxy", "/Library/Keychains/System.keychain"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                return result.returncode == 0
            except Exception as e:
                logger.warning(f"Failed to check certificate status: {e}")
                return False
        
        elif system == "Linux":
            cert_dir = Path("/usr/local/share/ca-certificates")
            return (cert_dir / "mitmproxy-ca-cert.pem").exists()
        
        elif system == "Windows":
            try:
                result = subprocess.run(
                    ["certutil", "-store", "Root", "mitmproxy"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                return result.returncode == 0
            except Exception as e:
                logger.warning(f"Failed to check certificate status: {e}")
                return False
        
        return False

    @staticmethod
    def generate() -> bool:
        """生成 mitmproxy CA 证书。"""
        try:
            logger.info("Generating mitmproxy CA certificate...")
            
            # 启动 mitmdump 以生成证书
            process = subprocess.Popen(
                ["mitmdump", "--listen-port", "7080"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # 等待证书生成
            import time
            for _ in range(30):  # 最多等待 30 秒
                if CertManager.CERT_PATH.exists():
                    time.sleep(0.5)
                    process.terminate()
                    process.wait(timeout=5)
                    logger.info("Certificate generated successfully")
                    return True
                time.sleep(1)
            
            process.terminate()
            logger.error("Timeout waiting for certificate generation")
            return False
            
        except Exception as e:
            logger.error(f"Failed to generate certificate: {e}")
            return False

    @staticmethod
    def install() -> bool:
        """安装证书到系统信任存储。"""
        system = platform.system()
        
        if not CertManager.cert_exists():
            logger.error("Certificate not found. Run 'generate' first.")
            return False
        
        try:
            if system == "Darwin":  # macOS
                logger.info("Installing certificate on macOS...")
                result = subprocess.run(
                    [
                        "sudo", "security", "add-trusted-cert", "-d", "-r", "trustRoot",
                        "-k", "/Library/Keychains/System.keychain",
                        str(CertManager.CERT_PATH)
                    ],
                    timeout=30
                )
                return result.returncode == 0
            
            elif system == "Linux":
                logger.info("Installing certificate on Linux...")
                cert_dir = Path("/usr/local/share/ca-certificates")
                cert_dir.mkdir(parents=True, exist_ok=True)
                
                # 复制证书
                subprocess.run(
                    ["sudo", "cp", str(CertManager.CERT_PATH), str(cert_dir / "mitmproxy-ca-cert.pem")],
                    timeout=30
                )
                
                # 更新 CA 证书
                result = subprocess.run(
                    ["sudo", "update-ca-certificates"],
                    timeout=30
                )
                return result.returncode == 0
            
            elif system == "Windows":
                logger.info("Installing certificate on Windows...")
                result = subprocess.run(
                    [
                        "certutil", "-addstore", "Root",
                        str(CertManager.CERT_PATH)
                    ],
                    timeout=30
                )
                return result.returncode == 0
            
            else:
                logger.error(f"Unsupported system: {system}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to install certificate: {e}")
            return False

    @staticmethod
    def remove() -> bool:
        """从系统信任存储移除证书。"""
        system = platform.system()
        
        try:
            if system == "Darwin":  # macOS
                logger.info("Removing certificate from macOS...")
                result = subprocess.run(
                    [
                        "sudo", "security", "delete-certificate", "-c", "mitmproxy",
                        "/Library/Keychains/System.keychain"
                    ],
                    timeout=30
                )
                return result.returncode == 0
            
            elif system == "Linux":
                logger.info("Removing certificate from Linux...")
                cert_path = Path("/usr/local/share/ca-certificates/mitmproxy-ca-cert.pem")
                if cert_path.exists():
                    subprocess.run(["sudo", "rm", str(cert_path)], timeout=30)
                
                result = subprocess.run(
                    ["sudo", "update-ca-certificates"],
                    timeout=30
                )
                return result.returncode == 0
            
            elif system == "Windows":
                logger.info("Removing certificate from Windows...")
                result = subprocess.run(
                    [
                        "certutil", "-delstore", "Root", "mitmproxy"
                    ],
                    timeout=30
                )
                return result.returncode == 0
            
            else:
                logger.error(f"Unsupported system: {system}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to remove certificate: {e}")
            return False
