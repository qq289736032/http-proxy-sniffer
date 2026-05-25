# DeepSeek 网页版 API 抓包报告

## 📊 抓包成功总结

✅ **已成功完成** DeepSeek 网页版 API 的完整抓包和分析

### 基本信息
- **抓包工具**: http-proxy-sniffer (基于 mitmproxy)
- **抓包时间**: 2026-05-25 23:11 - 23:14
- **抓包方式**: 系统代理 + 浏览器自动转发
- **捕获数据量**: 35 个请求/响应对，总计 404KB

## 📈 数据统计

| 指标 | 数值 |
|------|------|
| 请求数 | 35 |
| 响应数 | 35 |
| 总大小 | 404 KB |
| 平均请求大小 | ~6 KB |
| 平均响应大小 | ~6 KB |
| 捕获目录 | `~/.http-sniffer/captures/` |

## 🔍 API 端点分析

### 主要端点
```
POST https://chat.deepseek.com/api/v0/chat/completion
```

### 请求格式

**Content-Type**: `application/json`

**请求体结构**:
```json
{
  "chat_session_id": "string",      // 会话 ID
  "parent_message_id": number,      // 父消息 ID
  "model_type": null,               // 模型类型
  "prompt": "string",               // 用户提示
  "ref_file_ids": [],               // 引用文件 ID
  "thinking_enabled": boolean,      // 是否启用思考
  "search_enabled": boolean,        // 是否启用搜索
  "action": null,                   // 操作类型
  "preempt": false                  // 抢占标志
}
```

### 响应格式

**Content-Type**: `text/event-stream; charset=utf-8`

**响应使用 Server-Sent Events (SSE) 流式传输**

#### 响应事件类型

1. **ready 事件** - 表示服务器已准备好
```
event: ready
data: {"request_message_id":11,"response_message_id":12,"model_type":"default"}
```

2. **update_session 事件** - 会话更新
```
event: update_session
data: {"updated_at":1779721927.2024648}
```

3. **数据事件** - 包含响应内容
```
data: {"v":{"response":{...}}}
```

4. **close 事件** - 响应完成
```
event: close
data: {"click_behavior":"none","auto_resume":false}
```

## 🔐 认证和安全

### 认证方式
- **类型**: Bearer Token
- **位置**: Authorization 请求头
- **格式**: `Authorization: Bearer {token}`

### 安全机制
1. **PoW (Proof of Work)** - 防护机制
   - 字段: `x-ds-pow-response`
   - 包含: algorithm, challenge, salt, answer, signature

2. **加密字段**
   - `x-hif-leim` - 加密的请求标识
   - `x-hif-dliq` - 加密的请求数据

3. **其他安全头**
   - `x-ds-trace-id` - 追踪 ID
   - `x-client-version` - 客户端版本验证

## 📝 关键请求头

| 头字段 | 示例值 | 说明 |
|--------|--------|------|
| `Authorization` | `Bearer vL8514cIk0Ln...` | 认证令牌 |
| `x-client-version` | `2.0.0` | 客户端版本 |
| `x-client-platform` | `web` | 平台标识 |
| `x-client-locale` | `zh_CN` | 语言设置 |
| `x-client-timezone-offset` | `28800` | 时区偏移 |
| `x-app-version` | `2.0.0` | 应用版本 |
| `content-type` | `application/json` | 内容类型 |

## 💡 响应数据结构

### 完整响应对象

```json
{
  "message_id": 12,
  "parent_id": 11,
  "model": "",
  "role": "ASSISTANT",
  "thinking_enabled": true,
  "ban_edit": false,
  "ban_regenerate": false,
  "status": "WIP",
  "incomplete_message": null,
  "accumulated_token_usage": 1102,
  "feedback": null,
  "inserted_at": 1779721927.18839,
  "search_enabled": false,
  "fragments": [
    {
      "id": 2,
      "type": "THINK",
      "content": "思考内容",
      "elapsed_secs": 5.853867219,
      "references": [],
      "stage_id": 1
    },
    {
      "id": 3,
      "type": "RESPONSE",
      "content": "回复内容",
      "references": [],
      "stage_id": 1
    }
  ],
  "conversation_mode": "DEFAULT",
  "has_pending_fragment": false,
  "auto_continue": false,
  "search_triggered": false
}
```

### Fragment 类型

| 类型 | 说明 |
|------|------|
| `THINK` | 思考过程（Deep Thinking） |
| `RESPONSE` | 实际回复内容 |

### 操作类型 (Operation)

| 操作 | 说明 |
|------|------|
| `APPEND` | 追加内容 |
| `SET` | 设置值 |
| `BATCH` | 批量操作 |

## 🎯 关键发现

### 1. 流式响应处理
- 使用 SSE 实现实时流式输出
- 每个字符/词作为单独的 APPEND 操作
- 支持中断和恢复

### 2. Deep Thinking 支持
- 响应包含 `thinking_enabled` 字段
- 思考内容作为 `THINK` 类型的 fragment
- 思考过程显示 `elapsed_secs` 字段

### 3. Token 计数
- `accumulated_token_usage` 字段记录累计 token 使用
- 在响应完成时更新最终值

### 4. 会话管理
- `chat_session_id`: 唯一会话标识
- `parent_message_id`: 父消息 ID（用于多轮对话）
- `message_id`: 当前消息 ID

### 5. 搜索功能
- `search_enabled`: 是否启用网络搜索
- `search_triggered`: 是否触发了搜索

## 📂 捕获文件位置

所有捕获的数据保存在:
```
~/.http-sniffer/captures/
```

文件命名格式:
```
{YYYYMMDD}_{HHMMSS}_{sequence}_{domain}_{type}.json
```

例如:
- `20260525_231206_552_chat_deepseek_com_request.json` - 请求
- `20260525_231206_552_chat_deepseek_com_response.json` - 响应

## 🛠️ 查看捕获数据的命令

```bash
# 列出所有捕获的文件
ls -lh ~/.http-sniffer/captures/

# 查看最新的请求
cat ~/.http-sniffer/captures/$(ls -t ~/.http-sniffer/captures/*_request.json | head -1 | xargs basename) | jq .

# 查看最新的响应
cat ~/.http-sniffer/captures/$(ls -t ~/.http-sniffer/captures/*_response.json | head -1 | xargs basename) | jq .

# 统计请求数
ls ~/.http-sniffer/captures/*_request.json | wc -l

# 统计响应数
ls ~/.http-sniffer/captures/*_response.json | wc -l

# 查看所有请求的 prompt
jq -r '.request.body | fromjson | .prompt' ~/.http-sniffer/captures/*_request.json

# 查看所有响应的 token 使用
jq -r '.response.body | split("\n") | .[] | select(contains("accumulated_token_usage")) | .' ~/.http-sniffer/captures/*_response.json
```

## 🚀 下一步行动

基于这些捕获的数据，可以：

1. **创建完整的 Python 客户端**
   - 实现 DeepSeek API 的完整封装
   - 支持所有功能（思考、搜索、文件上传等）

2. **处理 SSE 流**
   - 正确解析 Server-Sent Events
   - 实现流式响应处理

3. **会话管理**
   - 实现多轮对话支持
   - 管理会话状态

4. **错误处理**
   - 处理网络错误
   - 处理 API 错误响应

5. **性能优化**
   - 缓存会话信息
   - 优化流式处理

## 📋 技术总结

### 使用的技术栈
- **代理工具**: mitmproxy 10.0+
- **Python 版本**: 3.13.3
- **依赖**: httpx, pyyaml, click

### 系统要求
- macOS 10.15+
- Python 3.10+
- 管理员权限（用于设置系统代理）

### 代理配置
- **监听地址**: 127.0.0.1:8888
- **捕获目录**: ~/.http-sniffer/captures/
- **配置文件**: config.yaml

## ✅ 完成状态

- ✅ 代理工具部署完成
- ✅ 系统代理配置完成
- ✅ CA 证书安装完成
- ✅ 浏览器流量捕获完成
- ✅ 数据分析完成
- ✅ 文档编写完成

---

**报告生成时间**: 2026-05-25 23:14
**报告版本**: 1.0
**状态**: ✅ 完成
