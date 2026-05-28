"""mitmproxy CA certificate management."""

import sys
import time
import subprocess
from pathlib import Path

CERT_DIR = Path.home() / ".mitmproxy"
CA_CERT = CERT_DIR / "mitmproxy-ca-cert.pem"
TEMP_PORT = 17870


def _os() -> str:
    if sys.platform == "darwin":
        return "macos"
    elif sys.platform == "win32":
        return "windows"
    elif sys.platform == "linux":
        return "linux"
    return "unknown"


def _find_mitmdump() -> Path:
    mitmdump_bin = Path(sys.executable).parent / "mitmdump"
    if mitmdump_bin.exists():
        return mitmdump_bin
    import shutil
    path = shutil.which("mitmdump")
    if path:
        return Path(path)
    raise FileNotFoundError("mitmdump not found. Install with: pip install mitmproxy")


def cert_exists() -> bool:
    return CA_CERT.exists()


def is_installed() -> bool:
    name = _os()
    if name == "macos":
        r = subprocess.run(
            ["security", "find-certificate", "-c", "mitmproxy",
             "/Library/Keychains/System.keychain"],
            capture_output=True, text=True,
        )
        return r.returncode == 0
    if name == "linux":
        return (Path("/usr/local/share/ca-certificates") / CA_CERT.name).exists()
    if name == "windows":
        r = subprocess.run(
            ["certutil", "-store", "Root", "mitmproxy"],
            capture_output=True, text=True,
        )
        return r.returncode == 0
    return False


def generate() -> bool:
    if CA_CERT.exists():
        return True
    try:
        mitmdump_bin = _find_mitmdump()
    except FileNotFoundError as e:
        print(f"  ✗ {e}")
        return False

    proc = subprocess.Popen(
        [str(mitmdump_bin), "--listen-port", str(TEMP_PORT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(30):
            if CA_CERT.exists():
                break
            time.sleep(1)
        else:
            return False
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()

    return CA_CERT.exists()


def install() -> bool:
    name = _os()
    if name == "macos":
        r = subprocess.run([
            "sudo", "security", "add-trusted-cert", "-d", "-r", "trustRoot",
            "-k", "/Library/Keychains/System.keychain", str(CA_CERT),
        ])
        return r.returncode == 0
    elif name == "linux":
        dest = Path("/usr/local/share/ca-certificates/") / CA_CERT.name
        subprocess.run(["sudo", "cp", str(CA_CERT), str(dest)], check=True)
        subprocess.run(["sudo", "update-ca-certificates"], check=True)
        return True
    elif name == "windows":
        r = subprocess.run(
            ["certutil", "-addstore", "Root", str(CA_CERT)],
            capture_output=True, text=True,
        )
        return r.returncode == 0
    return False


def remove() -> bool:
    name = _os()
    if name == "macos":
        r = subprocess.run(
            ["sudo", "security", "delete-certificate", "-c", "mitmproxy",
             "/Library/Keychains/System.keychain"],
            capture_output=True, text=True,
        )
        return r.returncode == 0
    elif name == "linux":
        dest = Path("/usr/local/share/ca-certificates") / CA_CERT.name
        if dest.exists():
            subprocess.run(["sudo", "rm", str(dest)])
            subprocess.run(["sudo", "update-ca-certificates", "--fresh"])
        return True
    elif name == "windows":
        r = subprocess.run(
            ["certutil", "-delstore", "Root", "mitmproxy"],
            capture_output=True, text=True,
        )
        return r.returncode == 0
    return False
