# HTTP Proxy Sniffer - 项目总结

## 项目概述

**HTTP Proxy Sniffer** 是从 `kiro-proxy-assistant` 项目中抽取出来的通用代理抓包工具。它移除了所有 Kiro IDE 特定的逻辑，保留了核心的代理和抓包功能，可用于任何 HTTPS 流量的拦截和记录。

## 核心特性

### 1. 通用代理功能
- 基于 mitmproxy 的 HTTPS 代理
- 支持任何应用的流量拦截
- 不限于特定的应用或服务

### 2. 灵活的过滤系统
- 按域名过滤（支持通配符）
- 按路径过滤（支持通配符）
- 按 HTTP 方法过滤
- 排除规则（优先级高于包含规则）

### 3. 自动捕获
- 将请求/响应自动保存为 JSON 文件
- 支持配置最大保存大小
- 可选的二进制内容保存

### 4. 灵活的日志系统
- 多个详细级别（0-3）
- 模块级别的日志配置
- 实时日志输出

## 项目结构

```
http-proxy-sniffer/
├── src/http_sniffer/
│   ├── __init__.py           # 包初始化
│   ├── __main__.py           # 模块入口
│   ├── cli.py                # CLI 命令行接口
│   ├── proxy.py              # mitmproxy addon（核心）
│   ├── capture.py            # 捕获管理器
│   ├── filter.py             # 过滤规则引擎
│   ├── config.py             # 配置管理
│   └── cert_manager.py       # 证书管理
├── tests/
│   ├── __init__.py
│   ├── test_config.py        # 配置测试
│   └── test_filter.py        # 过滤引擎测试
├── config.yaml.example       # 配置文件示例
├── pyproject.toml            # 项目配置
├── README.md                 # 项目文档
├── LICENSE                   # MIT 许可证
└── CONTRIBUTING.md           # 贡献指南
```

## 从 kiro-proxy-assistant 提取的内容

### 保留的模块
1. **CaptureManager** - 原始数据捕获管理器
   - 来自 `kiro_mitmproxy.py` 中的 `CaptureManager` 类
   - 功能：将请求/响应保存为 JSON 文件

2. **EventStream 编解码** - 可选扩展
   - 来自 `eventstream.py`
   - 可在未来版本中添加，用于支持特定的二进制协议

### 移除的内容
1. **Kiro 特定的请求转换** - `RequestConverter`
   - 将 Kiro 的 `conversationState` 转换为 OpenAI 格式
   - 不适用于通用代理

2. **Kiro 特定的响应适配** - `ResponseAdapter`
   - 将 OpenAI 响应转换为 AWS EventStream 格式
   - 不适用于通用代理

3. **模型路由** - `ModelRouter`
   - Kiro 特定的模型选择逻辑
   - 不适用于通用代理

4. **Provider 路由** - `ProviderRouter`
   - Kiro 特定的 LLM 后端路由
   - 不适用于通用代理

## 使用场景

1. **学习 API 调用流程**
   - 抓包 DeepSeek、OpenAI、Anthropic 等 API
   - 分析请求/响应格式
   - 学习认证机制

2. **Web 应用调试**
   - 调试网络请求
   - 分析 API 调用
   - 性能分析

3. **安全审计**
   - 分析第三方服务的 API 格式
   - 检查数据传输
   - 验证加密

4. **开发工具**
   - 作为开发工具链的一部分
   - 集成到 CI/CD 流程
   - 自动化测试

## 快速开始

### 1. 安装
```bash
git clone https://github.com/qq289736032/http-proxy-sniffer.git
cd http-proxy-sniffer
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

### 2. 安装证书
```bash
http-sniffer install-cert
```

### 3. 配置
```bash
cp config.yaml.example config.yaml
# 编辑 config.yaml，设置过滤规则
```

### 4. 启动
```bash
http-sniffer start
```

### 5. 配置浏览器代理
将浏览器代理设置为 `http://127.0.0.1:8888`

## 配置示例

### 抓包 DeepSeek API
```yaml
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
```

### 抓包 OpenAI API
```yaml
capture:
  enabled: true
  filters:
    domains:
      - "api.openai.com"
    paths:
      - "/v1/*"
    methods:
      - "POST"
```

## 捕获文件格式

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
    "method": "POST",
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

## 未来扩展

### 可能的功能
1. **EventStream 支持** - 添加 AWS EventStream 编解码
2. **请求修改** - 支持修改请求/响应
3. **性能分析** - 添加延迟和吞吐量分析
4. **数据导出** - 支持导出为 HAR、CSV 等格式
5. **Web UI** - 添加 Web 界面查看捕获数据
6. **插件系统** - 支持自定义处理逻辑

## 与 kiro-proxy-assistant 的关系

- **kiro-proxy-assistant** - Kiro IDE 专用代理，包含完整的请求转换和响应适配逻辑
- **http-proxy-sniffer** - 通用代理抓包工具，专注于流量拦截和记录

两个项目可以独立使用，也可以互补：
- 使用 http-proxy-sniffer 学习 API 格式
- 使用 kiro-proxy-assistant 在 Kiro IDE 中使用自定义 LLM

## 许可证

MIT © 2026 Jisen

## 相关项目

- [kiro-proxy-assistant](https://github.com/qq289736032/kiro-proxy-assistant) - Kiro IDE 专用代理
