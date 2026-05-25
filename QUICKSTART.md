# 快速开始指南

## 目标：抓包 DeepSeek 网页版

本指南将帮助你快速设置 HTTP Proxy Sniffer，用于学习 DeepSeek API 的调用方式。

## 前置要求

- Python 3.9+
- macOS / Linux / Windows
- 管理员权限（用于安装 CA 证书）

## 步骤 1：安装

```bash
# 克隆项目
git clone https://github.com/qq289736032/http-proxy-sniffer.git
cd http-proxy-sniffer

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# macOS / Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# 安装项目
pip install -e .
```

## 步骤 2：安装 CA 证书

这一步是必需的，以便代理可以解密 HTTPS 流量。

```bash
http-sniffer install-cert
```

系统会提示输入管理员密码。安装完成后，验证证书：

```bash
http-sniffer check-cert
```

你应该看到：
```
✓ Certificate file exists
✓ Certificate is installed and trusted
```

## 步骤 3：配置代理

创建配置文件：

```bash
cp config.yaml.example config.yaml
```

编辑 `config.yaml`，设置 DeepSeek 过滤规则：

```yaml
proxy:
  host: 127.0.0.1
  port: 8888

capture:
  enabled: true
  path: ~/.http-sniffer/captures/
  
  filters:
    domains:
      - "*.deepseek.com"
      - "api.deepseek.com"
    paths:
      - "/api/*"
      - "/chat/*"
    methods:
      - "POST"
      - "GET"

logging:
  level: INFO
  detail_level: 1
```

## 步骤 4：启动代理

在一个终端中启动代理：

```bash
http-sniffer start
```

你应该看到：
```
ℹ Starting proxy on http://127.0.0.1:8888
```

## 步骤 5：配置浏览器代理

### Chrome / Edge / Brave

1. 打开设置 → 高级 → 系统 → 打开代理设置
2. 配置 HTTP 代理：`127.0.0.1:8888`
3. 配置 HTTPS 代理：`127.0.0.1:8888`

### Firefox

1. 设置 → 网络设置 → 连接设置
2. 选择"手动代理配置"
3. HTTP 代理：`127.0.0.1`，端口：`8888`
4. HTTPS 代理：`127.0.0.1`，端口：`8888`

### Safari

1. 系统设置 → 网络 → Wi-Fi → 高级 → 代理
2. 配置 Web 代理（HTTP）：`127.0.0.1:8888`
3. 配置安全 Web 代理（HTTPS）：`127.0.0.1:8888`

## 步骤 6：开始抓包

1. 打开浏览器，访问 https://chat.deepseek.com
2. 登录你的 DeepSeek 账户
3. 发送一条消息
4. 在代理终端中，你应该看到类似的日志：

```
2026-05-25 10:30:45 [http_sniffer.proxy] INFO: [127.0.0.1:12345] Intercepting: POST https://api.deepseek.com/api/chat
2026-05-25 10:30:46 [http_sniffer.proxy] INFO: [127.0.0.1:12345] Response captured: 200
```

## 步骤 7：查看捕获的数据

捕获的请求和响应会保存在 `~/.http-sniffer/captures/` 目录中：

```bash
# 查看捕获的文件
ls -la ~/.http-sniffer/captures/

# 查看请求
cat ~/.http-sniffer/captures/*_request.json | jq .

# 查看响应
cat ~/.http-sniffer/captures/*_response.json | jq .
```

## 分析 API 格式

### 请求格式

打开 `*_request.json` 文件，你会看到：

```json
{
  "request": {
    "method": "POST",
    "url": "https://api.deepseek.com/api/chat",
    "headers": {
      "Content-Type": "application/json",
      "Authorization": "Bearer sk-...",
      ...
    },
    "body": "{...}"
  }
}
```

### 响应格式

打开 `*_response.json` 文件，你会看到：

```json
{
  "response": {
    "status_code": 200,
    "headers": {
      "Content-Type": "application/json",
      ...
    },
    "body": "{...}"
  }
}
```

## 常见问题

### Q: 代理启动失败，提示 "Address already in use"

A: 端口 8888 已被占用。修改 `config.yaml` 中的端口号，或关闭占用该端口的其他程序。

### Q: 浏览器无法访问网站

A: 检查以下几点：
1. 代理是否正在运行
2. 浏览器代理设置是否正确
3. CA 证书是否已安装
4. 防火墙是否阻止了代理

### Q: 没有看到捕获的文件

A: 检查以下几点：
1. `config.yaml` 中的 `capture.enabled` 是否为 `true`
2. 过滤规则是否正确（检查域名和路径）
3. 查看代理日志中是否有错误信息

### Q: 如何停止代理？

A: 在代理终端中按 `Ctrl+C`，或在另一个终端中运行：

```bash
http-sniffer stop
```

## 下一步

1. **分析 API 格式** - 研究捕获的请求/响应，理解 API 调用方式
2. **编写脚本** - 使用 Python 或其他语言调用 DeepSeek API
3. **集成到应用** - 将 API 集成到你的应用中
4. **扩展功能** - 添加自定义处理逻辑

## 获取帮助

- 查看 [README.md](README.md) 了解更多功能
- 查看 [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) 了解项目架构
- 查看 [config.yaml.example](config.yaml.example) 了解所有配置选项

## 清理

完成学习后，移除 CA 证书：

```bash
http-sniffer remove-cert
```

## 许可证

MIT © 2026 Jisen
