# HTTP Proxy Sniffer

一个通用的 HTTPS 代理抓包工具，基于 mitmproxy，用于拦截、记录和分析 HTTP/HTTPS 流量。

## 特性

- **通用代理** - 拦截任何 HTTPS 流量，不限于特定应用
- **灵活过滤** - 支持按域名、路径、方法等条件过滤
- **自动捕获** - 将请求/响应自动保存为 JSON 文件
- **实时日志** - 详细的日志输出，支持多个详细级别
- **易于扩展** - 模块化设计，易于添加自定义处理逻辑

## 快速开始

### 1. 安装

```bash
git clone https://github.com/qq289736032/http-proxy-sniffer.git
cd http-proxy-sniffer
python3 -m venv venv
source venv/bin/activate
python3 -m pip install -e .
```

### 2. 信任 mitmproxy CA 证书

```bash
# 一键安装
http-sniffer install-cert

# 或手动安装
mitmdump --listen-port 8888 &
while [ ! -f ~/.mitmproxy/mitmproxy-ca-cert.pem ]; do sleep 1; done
kill %1 2>/dev/null; wait %1 2>/dev/null

# macOS
sudo security add-trusted-cert -d -r trustRoot \
  -k /Library/Keychains/System.keychain \
  ~/.mitmproxy/mitmproxy-ca-cert.pem
```

### 3. 配置

```bash
cp config.yaml.example config.yaml
# 编辑 config.yaml，设置过滤规则和捕获路径
```

### 4. 启动

```bash
http-sniffer start
```

### 5. 配置浏览器代理

将浏览器代理设置为 `http://127.0.0.1:8888`

## 配置说明

### config.yaml

```yaml
proxy:
  host: 127.0.0.1
  port: 8888

# 捕获配置
capture:
  enabled: true
  path: ~/.http-sniffer/captures/
  
  # 过滤规则（只捕获匹配的请求）
  filters:
    # 按域名过滤（支持通配符）
    domains:
      - "*.deepseek.com"
      - "api.example.com"
    
    # 按路径过滤
    paths:
      - "/api/*"
      - "/chat/*"
    
    # 按方法过滤
    methods:
      - "POST"
      - "GET"
    
    # 排除规则（优先级高于包含规则）
    exclude_domains:
      - "*.cdn.com"
    
    exclude_paths:
      - "/health"
      - "/ping"

# 日志配置
logging:
  level: INFO
  detail_level: 1  # 0=minimal, 1=normal, 2=detailed, 3=full
  modules:
    proxy: DEBUG
    capture: INFO
```

## CLI 命令

| 命令 | 说明 |
|------|------|
| `http-sniffer start` | 启动代理 |
| `http-sniffer stop` | 停止代理 |
| `http-sniffer status` | 查看状态 |
| `http-sniffer logs` | 查看日志 |
| `http-sniffer install-cert` | 安装 CA 证书 |
| `http-sniffer remove-cert` | 移除 CA 证书 |

## 捕获文件格式

每个请求/响应对会生成两个 JSON 文件：

### request.json
```json
{
  "timestamp": "2026-05-25T10:30:45.123456",
  "capture_id": "20260525_103045_123_example.com",
  "type": "request",
  "metadata": {
    "client_id": "127.0.0.1:12345",
    "domain": "api.deepseek.com",
    "path": "/api/chat",
    "timestamp": "2026-05-25T10:30:45.123456"
  },
  "request": {
    "method": "POST",
    "url": "https://api.deepseek.com/api/chat",
    "headers": {
      "Content-Type": "application/json",
      "Authorization": "Bearer sk-..."
    },
    "body": "{...}",
    "body_size": 1024
  }
}
```

### response.json
```json
{
  "timestamp": "2026-05-25T10:30:46.234567",
  "capture_id": "20260525_103045_123_example.com",
  "type": "response",
  "metadata": {
    "client_id": "127.0.0.1:12345",
    "domain": "api.deepseek.com",
    "path": "/api/chat",
    "status_code": 200,
    "timestamp": "2026-05-25T10:30:46.234567"
  },
  "response": {
    "status_code": 200,
    "headers": {
      "Content-Type": "application/json",
      "Content-Length": "2048"
    },
    "body": "{...}",
    "body_size": 2048
  }
}
```

## 使用场景

- 学习 API 调用流程（如 DeepSeek、OpenAI 等）
- 调试 Web 应用的网络请求
- 分析第三方服务的 API 格式
- 性能分析和优化
- 安全审计

## 开发

```bash
# 激活虚拟环境
source venv/bin/activate

# 运行测试
pytest tests/ -v

# 前台运行代理
mitmdump -p 8888 -s src/http_sniffer/proxy.py -v

# 代码结构
src/http_sniffer/
├── __init__.py
├── __main__.py
├── cli.py              # CLI 入口
├── proxy.py            # mitmproxy addon（核心）
├── capture.py          # 捕获管理器
├── filter.py           # 过滤规则引擎
├── config.py           # 配置管理
└── cert_manager.py     # 证书管理
```

## 系统要求

- Python 3.9+
- macOS / Linux / Windows
- mitmproxy 10.0+

## 许可证

MIT © 2026

## 相关项目

- [kiro-proxy-assistant](https://github.com/qq289736032/kiro-proxy-assistant) - Kiro IDE 专用代理
