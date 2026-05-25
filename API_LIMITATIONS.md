# DeepSeek 网页版 API 限制分析

## 📋 功能对比

### ✅ 网页版 API 支持的功能

| 功能 | 支持 | 说明 |
|------|------|------|
| 基础对话 | ✅ | 支持多轮对话 |
| Deep Thinking | ✅ | 支持思考过程 |
| 网络搜索 | ✅ | 可启用搜索功能 |
| 文件上传 | ✅ | 支持 ref_file_ids |
| 流式响应 | ✅ | SSE 格式 |
| Token 计数 | ✅ | accumulated_token_usage |
| 会话管理 | ✅ | chat_session_id |

### ❌ 网页版 API 不支持的功能

| 功能 | 支持 | 说明 |
|------|------|------|
| **Tools/Functions** | ❌ | **不支持工具调用** |
| **Function Calling** | ❌ | **不支持函数调用** |
| **Vision/图像识别** | ❌ | 纯文本模型 |
| **音频处理** | ❌ | 不支持音频输入/输出 |
| **代码执行** | ❌ | 不支持直接代码执行 |

## 🔍 API 请求体分析

### 网页版 API 请求字段

```json
{
  "chat_session_id": "string",      // 会话 ID
  "parent_message_id": number,      // 父消息 ID
  "model_type": null,               // 模型类型（目前为 null）
  "prompt": "string",               // 用户提示
  "ref_file_ids": [],               // 引用文件 ID
  "thinking_enabled": boolean,      // 是否启用思考
  "search_enabled": boolean,        // 是否启用搜索
  "action": null,                   // 操作类型（目前为 null）
  "preempt": false                  // 抢占标志
}
```

**关键发现**: 没有 `tools` 或 `functions` 字段

### 官方 API 请求体（对比）

```json
{
  "model": "deepseek-chat",
  "messages": [...],
  "tools": [...],                   // ← 官方 API 支持
  "tool_choice": "auto",            // ← 官方 API 支持
  "temperature": 1.0,
  "max_tokens": 8000
}
```

## 📊 API 响应体分析

### 网页版 API 响应

```json
{
  "message_id": 12,
  "parent_id": 11,
  "role": "ASSISTANT",
  "status": "FINISHED",
  "fragments": [
    {
      "type": "THINK",      // 思考内容
      "content": "..."
    },
    {
      "type": "RESPONSE",   // 回复内容
      "content": "..."
    }
  ],
  "accumulated_token_usage": 1510
}
```

**关键发现**: 没有 `tool_calls` 或 `function_calls` 字段

### 官方 API 响应（对比）

```json
{
  "choices": [{
    "message": {
      "role": "assistant",
      "content": "...",
      "tool_calls": [...]   // ← 官方 API 支持
    }
  }],
  "usage": {
    "prompt_tokens": 100,
    "completion_tokens": 50
  }
}
```

## 🎯 结论

### 网页版 API 的限制

1. **不支持 Tools/Functions** - 无法调用工具或函数
2. **不支持 Vision** - 无法处理图像
3. **不支持代码执行** - 无法直接执行代码
4. **不支持音频** - 无法处理音频

### 对 Claude Code 的影响

如果要用网页版 API 作为 Claude Code 的后端：

| 功能 | 状态 | 说明 |
|------|------|------|
| 基础代码生成 | ✅ | 可以 |
| 代码解释 | ✅ | 可以 |
| 代码审查 | ✅ | 可以 |
| **代码执行** | ❌ | 不支持 |
| **工具调用** | ❌ | 不支持 |
| **文件操作** | ❌ | 不支持 |
| **Shell 命令** | ❌ | 不支持 |

## 💡 解决方案

### 方案 1: 仅用于代码生成（推荐）
- 使用网页版 API 进行代码生成和讨论
- 不依赖 tools 功能
- 完全免费

### 方案 2: 混合方案
- 网页版 API: 代码生成、讨论、分析
- 官方 API: 需要 tools 的功能
- 需要 API Key

### 方案 3: 自己实现 Tools
- 创建本地 tools 处理层
- 网页版 API 生成 tool 调用意图
- 本地执行 tools
- 复杂度高

## 🔧 建议

基于当前的限制，我建议：

1. **创建适配器** - 将网页版 API 适配为 OpenAI 兼容格式
2. **禁用 tools** - 在 Claude Code 中不使用 tools 功能
3. **用于代码生成** - 主要用于代码生成和讨论
4. **保留官方 API** - 如果需要 tools，保留官方 API 作为备选

## 📝 总结

网页版 API 适合用于：
- ✅ 代码生成
- ✅ 代码讨论
- ✅ 代码审查
- ✅ 文档编写
- ✅ 问题解答

网页版 API 不适合用于：
- ❌ 需要工具调用的任务
- ❌ 需要代码执行的任务
- ❌ 需要文件操作的任务
- ❌ 需要 Shell 命令的任务

---

**分析时间**: 2026-05-25
**数据来源**: 35 个捕获的请求/响应对
**结论**: 网页版 API 可用于 Claude Code，但功能受限
