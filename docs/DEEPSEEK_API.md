# DeepSeek API 文档

基于抓包分析的 DeepSeek 网页版 API 文档。

## API 端点

### 聊天完成

**URL**: `https://chat.deepseek.com/api/v0/chat/completion`

**方法**: `POST`

**响应类型**: `Server-Sent Events (SSE)` 流式响应

## 请求格式

### 请求头

```
Content-Type: application/json
Authorization: Bearer [token]
Cookie: [session cookies]
User-Agent: [browser user agent]
```

### 请求体

```json
{
  "chat_session_id": "a04302ea-cf72-449f-8b77-63424cb13ed0",
  "parent_message_id": 2,
  "model_type": null,
  "prompt": "你好",
  "ref_file_ids": [],
  "thinking_enabled": false,
  "search_enabled": true,
  "action": null,
  "preempt": false
}
```

### 请求参数说明

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `chat_session_id` | string | ✓ | 聊天会话 ID |
| `parent_message_id` | integer | ✓ | 父消息 ID（对话历史中的消息 ID） |
| `model_type` | string/null | ✗ | 模型类型，null 表示使用默认模型 |
| `prompt` | string | ✓ | 用户输入的提示词 |
| `ref_file_ids` | array | ✗ | 引用的文件 ID 列表 |
| `thinking_enabled` | boolean | ✗ | 是否启用思考模式（深度思考） |
| `search_enabled` | boolean | ✗ | 是否启用网络搜索 |
| `action` | string/null | ✗ | 操作类型 |
| `preempt` | boolean | ✗ | 是否抢占（中断之前的请求） |

## 响应格式

### 响应类型

Server-Sent Events (SSE) 流式响应，每行一个事件。

### 事件类型

#### 1. `ready` 事件

表示服务器已准备好处理请求。

```
event: ready
data: {"request_message_id":3,"response_message_id":4,"model_type":"default"}
```

**数据字段**:
- `request_message_id`: 请求消息 ID
- `response_message_id`: 响应消息 ID
- `model_type`: 使用的模型类型

#### 2. `update_session` 事件

会话更新事件。

```
event: update_session
data: {"updated_at":1779718633.5280628}
```

**数据字段**:
- `updated_at`: 更新时间戳

#### 3. 数据更新事件（无 event 字段）

包含响应内容的更新。

**类型 A：完整响应对象**

```
data: {"v":{"response":{"message_id":4,"parent_id":3,"model":"","role":"ASSISTANT","thinking_enabled":false,"ban_edit":false,"ban_regenerate":false,"status":"WIP","incomplete_message":null,"accumulated_token_usage":60,"feedback":null,"inserted_at":1779718633.516409,"search_enabled":true,"fragments":[{"id":2,"type":"RESPONSE","content":"你好","references":[],"stage_id":1}],"conversation_mode":"DEFAULT","has_pending_fragment":false,"auto_continue":false,"search_triggered":false}}}
```

**响应对象字段**:
- `message_id`: 消息 ID
- `parent_id`: 父消息 ID
- `model`: 使用的模型名称
- `role`: 角色（ASSISTANT）
- `thinking_enabled`: 是否启用思考
- `status`: 消息状态（WIP = Work In Progress, FINISHED = 已完成）
- `accumulated_token_usage`: 累计 token 使用数
- `fragments`: 消息片段数组
  - `id`: 片段 ID
  - `type`: 片段类型（RESPONSE）
  - `content`: 片段内容
  - `references`: 引用列表
  - `stage_id`: 阶段 ID
- `search_enabled`: 是否启用搜索
- `search_triggered`: 是否触发搜索

**类型 B：内容追加**

```
data: {"p":"response/fragments/-1/content","o":"APPEND","v":"呀"}
```

**字段说明**:
- `p`: 路径（JSON Patch 格式）
- `o`: 操作（APPEND = 追加）
- `v`: 值

**类型 C：值更新**

```
data: {"v":"！"}
```

简化格式，直接追加值。

**类型 D：批量操作**

```
data: {"p":"response","o":"BATCH","v":[{"p":"accumulated_token_usage","v":100},{"p":"quasi_status","v":"FINISHED"}]}
```

**字段说明**:
- `p`: 路径
- `o`: 操作（BATCH = 批量）
- `v`: 操作数组

**类型 E：状态设置**

```
data: {"p":"response/status","o":"SET","v":"FINISHED"}
```

**字段说明**:
- `p`: 路径
- `o`: 操作（SET = 设置）
- `v`: 新值

#### 4. `close` 事件

表示流已关闭。

```
event: close
data: {"click_behavior":"none","auto_resume":false}
```

**数据字段**:
- `click_behavior`: 点击行为
- `auto_resume`: 是否自动恢复

## 完整交互流程

### 1. 获取会话 ID

首先需要获取 `chat_session_id`。这通常在访问 DeepSeek 网页时自动创建。

### 2. 发送消息

```bash
curl -X POST 'https://chat.deepseek.com/api/v0/chat/completion' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer [token]' \
  -d '{
    "chat_session_id": "a04302ea-cf72-449f-8b77-63424cb13ed0",
    "parent_message_id": 2,
    "model_type": null,
    "prompt": "你好",
    "ref_file_ids": [],
    "thinking_enabled": false,
    "search_enabled": true,
    "action": null,
    "preempt": false
  }'
```

### 3. 处理流式响应

逐行读取响应，解析每个事件。

## 消息状态

- `WIP`: Work In Progress（处理中）
- `FINISHED`: 已完成

## 特殊功能

### 启用深度思考

设置 `thinking_enabled: true`

### 启用网络搜索

设置 `search_enabled: true`

### 中断之前的请求

设置 `preempt: true`

## 错误处理

如果请求失败，HTTP 状态码会是 4xx 或 5xx。

## 速率限制

根据 DeepSeek 的政策，可能存在速率限制。

## 认证

需要有效的 Bearer token，通常通过登录获取。

## 示例

### Python 示例

见 `deepseek_client.py`

### JavaScript 示例

```javascript
const response = await fetch('https://chat.deepseek.com/api/v0/chat/completion', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify({
    chat_session_id: sessionId,
    parent_message_id: parentId,
    model_type: null,
    prompt: userMessage,
    ref_file_ids: [],
    thinking_enabled: false,
    search_enabled: true,
    action: null,
    preempt: false
  })
});

const reader = response.body.getReader();
const decoder = new TextDecoder();

while (true) {
  const { done, value } = await reader.read();
  if (done) break;
  
  const chunk = decoder.decode(value);
  const lines = chunk.split('\n');
  
  for (const line of lines) {
    if (line.startsWith('event: ')) {
      const eventType = line.slice(7);
      console.log('Event:', eventType);
    } else if (line.startsWith('data: ')) {
      const data = JSON.parse(line.slice(6));
      console.log('Data:', data);
    }
  }
}
```

## 注意事项

1. **Token 管理**: 确保 token 有效且未过期
2. **会话管理**: 每个会话有独立的消息历史
3. **流式处理**: 必须正确处理 SSE 流式响应
4. **错误恢复**: 实现重试机制处理网络错误
5. **速率限制**: 遵守 API 速率限制

## 相关资源

- [Server-Sent Events (SSE) 规范](https://html.spec.whatwg.org/multipage/server-sent-events.html)
- [JSON Patch (RFC 6902)](https://tools.ietf.org/html/rfc6902)
