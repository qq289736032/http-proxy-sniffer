# DS2API 项目分析报告

## 📌 项目概述

**DS2API** 是一个开源项目，将 DeepSeek Web 对话能力转换为 OpenAI、Claude 与 Gemini 兼容 API。

- **GitHub**: https://github.com/CJackHwang/ds2api
- **状态**: 已归档（2026-05-13）
- **Stars**: 4.6k
- **Forks**: 1.5k
- **语言**: Go (74.1%) + JavaScript (24.8%)
- **License**: AGPL-3.0

## 🎯 核心功能

### 1. 协议适配
- ✅ **OpenAI 兼容** - `/v1/chat/completions`、`/v1/models`、`/v1/embeddings` 等
- ✅ **Claude 兼容** - `/anthropic/v1/messages`、`/anthropic/v1/models`
- ✅ **Gemini 兼容** - `/v1beta/models/{model}:generateContent`
- ✅ **Ollama 兼容** - `/api/version`、`/api/tags`

### 2. 核心能力
| 功能 | 说明 |
|------|------|
| **多账号轮询** | 自动 token 刷新、邮箱/手机号双登录 |
| **并发队列控制** | 每账号 in-flight 上限 + 等待队列 |
| **DeepSeek PoW** | 纯 Go 高性能实现（毫秒级） |
| **Tool Calling** | 防泄漏处理、DSML 格式支持 |
| **Admin API** | 配置管理、热更新、账号测试 |
| **WebUI 管理台** | React 前端，中英文双语 |

### 3. 模型支持

#### OpenAI 接口
- `deepseek-v4-flash` / `deepseek-v4-flash-nothinking`
- `deepseek-v4-pro` / `deepseek-v4-pro-nothinking`
- `deepseek-v4-flash-search` / `deepseek-v4-flash-search-nothinking`
- `deepseek-v4-pro-search` / `deepseek-v4-pro-search-nothinking`
- `deepseek-v4-vision` / `deepseek-v4-vision-nothinking`

#### Claude 接口映射
- `claude-sonnet-4-6` → `deepseek-v4-flash`
- `claude-opus-4-6` → `deepseek-v4-pro`
- `claude-haiku-4-5` → `deepseek-v4-flash`

#### Gemini 接口映射
- `gemini-2.5-*` → DeepSeek 原生模型
- `gemini-3*` → DeepSeek 原生模型

## 🏗️ 架构设计

### 后端架构
```
┌─────────────────────────────────────────┐
│         客户端请求                       │
│  (OpenAI/Claude/Gemini SDK)             │
└────────────────┬────────────────────────┘
                 │
         ┌───────▼────────┐
         │   DS2API Go    │
         │   主服务       │
         ├────────────────┤
         │ • 协议转换     │
         │ • 账号管理     │
         │ • 并发控制     │
         │ • PoW 计算     │
         │ • Tool 处理    │
         └───────┬────────┘
                 │
    ┌────────────┼────────────┐
    │            │            │
┌───▼──┐  ┌─────▼────┐  ┌────▼────┐
│Vercel│  │ DeepSeek │  │ WebUI   │
│Node  │  │ Web API  │  │ React   │
│流式  │  │          │  │ 管理台  │
└──────┘  └──────────┘  └─────────┘
```

### 关键模块
- **cmd/ds2api/** - 主程序入口
- **api/** - API 路由和处理
- **internal/** - 核心业务逻辑
- **webui/** - React 管理台
- **pow/** - PoW 计算实现

## 🔧 部署方式

### 1. Release 构建包（推荐）
```bash
tar -xzf ds2api_<tag>_linux_amd64.tar.gz
cd ds2api_<tag>_linux_amd64
cp config.example.json config.json
./ds2api
```

### 2. Docker 部署
```bash
cp .env.example .env
cp config.example.json config.json
docker-compose up -d
```

### 3. Vercel 部署
- Fork 仓库
- 在 Vercel 导入项目
- 配置环境变量
- 自动部署

### 4. 本地源码运行
```bash
git clone https://github.com/CJackHwang/ds2api.git
cd ds2api
cp config.example.json config.json
go run ./cmd/ds2api
```

## 📋 配置说明

### 关键配置字段

```json
{
  "keys": ["your-api-key"],           // 客户端访问密钥
  "accounts": [                        // DeepSeek 托管账号
    {
      "email": "your@email.com",
      "password": "password",
      "proxy": "http://proxy:port"
    }
  ],
  "model_aliases": {                   // 模型别名映射
    "gpt-4": "deepseek-v4-pro",
    "claude-opus": "deepseek-v4-pro"
  },
  "runtime": {                         // 并发控制
    "account_max_inflight": 2,
    "account_max_queue": 8
  },
  "auto_delete": {                     // 会话清理策略
    "mode": "single"
  },
  "current_input_file": {              // 上下文拆分上传
    "enabled": true,
    "threshold": 0
  },
  "thinking_injection": {              // 思考增强提示词
    "enabled": true,
    "prompt": "..."
  }
}
```

## 🔐 鉴权模式

### 两种认证方式

1. **托管账号模式**
   - 传入 config.keys 中的 key
   - 服务自动轮询选择账号
   - 支持 `X-Ds2-Target-Account` 指定账号

2. **直通 Token 模式**
   - 传入 token 不在 config.keys 中
   - 直接作为 DeepSeek token 使用

## 🚀 并发模型

```
每账号可用并发 = DS2API_ACCOUNT_MAX_INFLIGHT（默认 2）
建议并发值 = 账号数量 × 每账号并发上限
等待队列上限 = DS2API_ACCOUNT_MAX_QUEUE（默认 = 建议并发值）
429 阈值 = in-flight + 等待队列 ≈ 账号数量 × 4
```

## 🛠️ Tool Call 适配

### 支持的格式

1. **DSML 格式**（推荐）
```xml
<|DSML|tool_calls>
<|DSML|invoke name="function_name">
<|DSML|parameter name="param_name">value
```

2. **Canonical XML**（兼容）
```xml
<tool_calls>
<invoke name="function_name">
<parameter name="param_name">value
```

### 防泄漏处理
- 只在非 Markdown 代码上下文启用执行型 toolcall 识别
- Fenced code block 和行内 code span 中的示例默认不触发
- 支持 `tool_choice`（`auto`/`none`/`required`）

## 📊 与我们项目的对比

| 功能 | http-proxy-sniffer | DS2API |
|------|-------------------|--------|
| **语言** | Python | Go |
| **功能** | 抓包工具 | API 适配器 |
| **协议支持** | 单一 | 多协议 |
| **部署** | 本地 | 本地/Docker/Vercel |
| **管理台** | 无 | React WebUI |
| **Tool 支持** | 无 | 完整支持 |
| **并发控制** | 无 | 完整队列管理 |

## 💡 对我们的启示

### 1. 架构设计
- 使用 Go 实现高性能后端
- 分离流式处理（Vercel Node）
- 前端管理台（React）

### 2. 功能实现
- **Tool Call 处理** - DSML 格式支持
- **并发管理** - 队列 + in-flight 控制
- **多协议适配** - OpenAI/Claude/Gemini

### 3. 部署策略
- 多种部署方式（本地/Docker/Vercel）
- 环境变量配置
- 自动化构建（GitHub Actions）

### 4. 关键技术点
- **PoW 计算** - 纯 Go 实现
- **Token 管理** - 自动刷新
- **防泄漏处理** - Tool call 安全

## 🎯 建议方案

### 方案 1: 直接使用 DS2API
**优点**:
- 功能完整
- 社区活跃
- 部署简单

**缺点**:
- 项目已归档
- 可能不再维护

### 方案 2: 基于 DS2API 改进
**优点**:
- 学习现有实现
- 可定制化
- 保持活跃

**缺点**:
- 需要 Go 开发
- 维护成本高

### 方案 3: 结合两个项目
**优点**:
- 结合抓包工具和 API 适配
- 完整的学习链路
- 可扩展性强

**缺点**:
- 复杂度高
- 需要多语言支持

## 📝 总结

DS2API 是一个**成熟的、功能完整的 DeepSeek API 适配器**，提供了：

1. ✅ 多协议支持（OpenAI/Claude/Gemini）
2. ✅ 完整的 Tool Call 处理
3. ✅ 高效的并发管理
4. ✅ 灵活的部署方式
5. ✅ 专业的管理台

### 对 Claude Code 的意义

使用 DS2API + 我们的抓包工具，可以：

1. **用网页版 API** - 通过 Bearer Token
2. **支持 Tool Calling** - 虽然网页版 API 本身不支持，但 DS2API 可以模拟
3. **多协议兼容** - Claude Code 可以直接使用
4. **完整的管理** - WebUI 管理台

### 下一步建议

1. **评估 DS2API** - 是否满足需求
2. **集成抓包工具** - 用于调试和监控
3. **定制化开发** - 根据需要修改
4. **部署上线** - 选择合适的部署方式

---

**分析时间**: 2026-05-25
**项目状态**: 已归档（2026-05-13）
**最新版本**: v4.6.1
