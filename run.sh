#!/bin/bash

# HTTP Proxy Sniffer - 一键启动脚本
# 功能: 自动设置代理、启动代理、停止时自动恢复

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv"
PYTHON="$VENV_DIR/bin/python"

echo "=========================================="
echo "HTTP Proxy Sniffer"
echo "=========================================="
echo ""

# 检查虚拟环境
if [ ! -d "$VENV_DIR" ]; then
    echo "❌ 虚拟环境不存在"
    echo "请先运行:"
    echo "  cd $PROJECT_DIR"
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -e ."
    exit 1
fi

# 激活虚拟环境
source "$VENV_DIR/bin/activate"

# 检查 CA 证书
echo "🔐 检查 CA 证书..."
if ! $PYTHON -c "from http_sniffer.cert_manager import CertManager; exit(0 if CertManager.is_installed() else 1)" 2>/dev/null; then
    echo "⚠️  CA 证书未安装"
    read -p "是否现在安装? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        http-sniffer install-cert
    else
        echo "❌ 无法启动代理（需要 CA 证书）"
        exit 1
    fi
fi

# 创建捕获目录
mkdir -p ~/.http-sniffer/captures/

# 设置代理
echo ""
echo "📡 设置系统代理..."
$PYTHON "$PROJECT_DIR/proxy_manager.py" enable

# 启动代理
echo ""
echo "✅ 启动代理服务..."
echo "=========================================="
echo "代理地址: http://127.0.0.1:8888"
echo "捕获目录: ~/.http-sniffer/captures/"
echo "=========================================="
echo ""
echo "📝 现在可以打开 Chrome 访问:"
echo "  https://chat.deepseek.com"
echo ""
echo "📊 在另一个终端查看捕获的数据:"
echo "  ls -lh ~/.http-sniffer/captures/"
echo "  cat ~/.http-sniffer/captures/*_request.json | jq ."
echo "  cat ~/.http-sniffer/captures/*_response.json | jq ."
echo ""
echo "⏹️  按 Ctrl+C 停止代理"
echo "=========================================="
echo ""

# 启动代理
trap cleanup EXIT

cleanup() {
    echo ""
    echo "🛑 停止代理..."
    echo "🧹 恢复系统代理..."
    $PYTHON "$PROJECT_DIR/proxy_manager.py" disable
    echo "✅ 完成"
}

mitmdump -p 8888 -s "$PROJECT_DIR/src/http_sniffer/proxy.py" -v
