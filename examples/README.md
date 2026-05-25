# DeepSeek API 示例

本目录包含 DeepSeek API 的使用示例。

## 文件说明

### deepseek_client.py

DeepSeek API 客户端实现，包含：

- `DeepSeekClient`: 主客户端类，用于发送请求和处理流式响应
- `DeepSeekStreamProcessor`: 流式响应处理器，用于解析和提取数据

### deepseek_example.py

使用示例，包含：

- `example_simple_chat()`: 简单聊天示例
- `example_with_search()`: 启用搜索的示例
- `example_with_thinking()`: 启用深度思考的示例
- `example_multi_turn_conversation()`: 多轮对话示例
- `example_parse_response()`: 响应解析示例

## 快速开始

### 1. 获取 Token

从 DeepSeek 网页版获取 Bearer token：

1. 打开 https://chat.deepseek.com
2. 打开浏览器 DevTools（F12）
3. 切换到 Network 标签
4. 发送一条消息
5. 找到 `/api/v0/chat/completion` 请求
6. 在 Request Headers 中复制 `Authorization` 头的值（去掉 "Bearer " 前缀）

### 2. 获取会话 ID

会话 ID 可以从响应中获取，或者从浏览器的 URL 中提取。

### 3. 运行示例

```bash
# 设置环境变量
export DEEPSEEK_TOKEN="your-bearer-token"

# 运行示例
python deepseek_example.py
```

## 使用 DeepSeekClient

### 基本用法

```python
from deepseek_client import DeepSeekClient, DeepSeekStreamProcessor

# 创建客户端
with DeepSeekClient(token="your-token") as client:
    # 创建处理器
    processor = DeepSeekStreamProcessor()
    
    # 发送消息
    for event_data in client.send_message(
        chat_session_id="session-id",
        parent_message_id=0,
        prompt="你好"
    ):
        processor.process_event(event_data)
    
    # 获取结果
    result = processor.get_result()
    print(result['content'])
```

### 启用搜索

```python
for event_data in client.send_message(
    chat_session_id="session-id",
    parent_message_id=0,
    prompt="今天的天气如何？",
    search_enabled=True  # 启用搜索
):
    processor.process_event(event_data)
```

### 启用深度思考

```python
for event_data in client.send_message(
    chat_session_id="session-id",
    parent_message_id=0,
    prompt="解释量子计算",
    thinking_enabled=True  # 启用深度思考
):
    processor.process_event(event_data)
```

### 实时输出

```python
for event_data in client.send_message(...):
    processor.process_event(event_data)
    
    # 实时输出内容
    if event_data["type"] == "data":
        data = event_data["data"]
        if "v" in data and len(data) == 1 and isinstance(data["v"], str):
            print(data["v"], end="", flush=True)
```

## API 参数说明

### send_message() 参数

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `chat_session_id` | str | ✓ | 聊天会话 ID |
| `parent_message_id` | int | ✓ | 父消息 ID |
| `prompt` | str | ✓ | 用户输入 |
| `model_type` | str/None | ✗ | 模型类型 |
| `thinking_enabled` | bool | ✗ | 启用深度思考 |
| `search_enabled` | bool | ✗ | 启用网络搜索 |
| `ref_file_ids` | list | ✗ | 引用的文件 ID |
| `action` | str/None | ✗ | 操作类型 |
| `preempt` | bool | ✗ | 是否抢占 |

## 响应格式

### 处理器结果

```python
result = processor.get_result()
# {
#     "content": "完整的回复内容",
#     "token_usage": 100,
#     "status": "FINISHED"
# }
```

## 错误处理

```python
try:
    for event_data in client.send_message(...):
        processor.process_event(event_data)
except Exception as e:
    print(f"Error: {e}")
```

## 常见问题

### Q: 如何获取会话 ID？

A: 访问 DeepSeek 网页版时会自动创建会话。可以从浏览器 DevTools 的 Network 标签中的请求中获取。

### Q: Token 过期了怎么办？

A: 重新登录 DeepSeek 网页版，获取新的 token。

### Q: 如何处理多轮对话？

A: 每次发送消息后，使用响应中的 `response_message_id` 作为下一次请求的 `parent_message_id`。

### Q: 如何实现流式输出？

A: 在处理事件时，检查数据类型并实时输出内容。

## 相关文档

- [DeepSeek API 文档](../docs/DEEPSEEK_API.md)
- [HTTP Proxy Sniffer 文档](../README.md)

## 许可证

MIT © 2026 Jisen
