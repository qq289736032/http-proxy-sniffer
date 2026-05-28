# HTTP Proxy Sniffer

基于 mitmproxy 的通用 HTTPS 代理抓包工具，用于拦截和记录 HTTP/HTTPS 流量。

[English](README.md)

## 特性

- 拦截任意 HTTPS 流量
- 灵活的过滤规则：按域名、路径、HTTP 方法过滤（支持通配符）
- 自动将请求/响应保存为 JSON 文件
- CLI 管理代理生命周期和证书

## 安装

```bash
git clone https://github.com/qq289736032/http-proxy-sniffer.git
cd http-proxy-sniffer
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## 使用

```bash
# 安装 CA 证书（首次使用需要）
http-sniffer install-cert

# 配置过滤规则
cp config.yaml.example config.yaml
# 编辑 config.yaml

# 启动代理
http-sniffer start

# 将浏览器代理设置为 http://127.0.0.1:8888
```

## CLI 命令

| 命令 | 说明 |
|------|------|
| `http-sniffer start` | 启动代理 |
| `http-sniffer stop` | 停止代理 |
| `http-sniffer status` | 查看状态 |
| `http-sniffer install-cert` | 安装 CA 证书 |
| `http-sniffer remove-cert` | 移除 CA 证书 |
| `http-sniffer check-cert` | 检查证书状态 |

## 配置

完整选项参见 [config.yaml.example](config.yaml.example)，核心配置：

```yaml
proxy:
  host: 127.0.0.1
  port: 8888

capture:
  enabled: true
  path: ~/.http-sniffer/captures/
  filters:
    domains: ["*.deepseek.com"]
    paths: ["/api/*"]
    methods: ["POST"]
    exclude_paths: ["/health"]
```

## 捕获格式

每个请求/响应对生成两个 JSON 文件：

```
~/.http-sniffer/captures/
├── 20260525_103045_123_api_deepseek_com_request.json
└── 20260525_103045_123_api_deepseek_com_response.json
```

## 系统要求

- Python 3.9+
- mitmproxy 10.0+

## 许可证

MIT
