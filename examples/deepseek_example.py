"""DeepSeek API 使用示例。"""

import json
import logging
from deepseek_client import DeepSeekClient, DeepSeekStreamProcessor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s"
)
logger = logging.getLogger(__name__)


def example_simple_chat():
    """简单聊天示例。"""
    print("\n=== 简单聊天示例 ===\n")

    # 需要替换为实际的 token 和会话 ID
    token = "your-bearer-token"
    chat_session_id = "your-session-id"
    parent_message_id = 0

    try:
        with DeepSeekClient(token) as client:
            processor = DeepSeekStreamProcessor()

            print("发送消息: 你好，请介绍一下你自己")
            print("-" * 50)

            for event_data in client.send_message(
                chat_session_id=chat_session_id,
                parent_message_id=parent_message_id,
                prompt="你好，请介绍一下你自己",
            ):
                processor.process_event(event_data)

                # 实时输出内容
                if event_data["type"] == "data":
                    data = event_data["data"]
                    if "v" in data and len(data) == 1 and isinstance(data["v"], str):
                        print(data["v"], end="", flush=True)

            print("\n" + "-" * 50)
            result = processor.get_result()
            print(f"\n完整内容:\n{result['content']}")
            print(f"\nToken 使用: {result['token_usage']}")
            print(f"状态: {result['status']}")

    except Exception as e:
        logger.error(f"Error: {e}")


def example_with_search():
    """启用搜索的示例。"""
    print("\n=== 启用搜索示例 ===\n")

    token = "your-bearer-token"
    chat_session_id = "your-session-id"
    parent_message_id = 0

    try:
        with DeepSeekClient(token) as client:
            processor = DeepSeekStreamProcessor()

            print("发送消息: 今天的天气如何？")
            print("-" * 50)

            for event_data in client.send_message(
                chat_session_id=chat_session_id,
                parent_message_id=parent_message_id,
                prompt="今天的天气如何？",
                search_enabled=True,  # 启用搜索
            ):
                processor.process_event(event_data)

            print("\n" + "-" * 50)
            result = processor.get_result()
            print(f"\n完整内容:\n{result['content']}")
            print(f"\nToken 使用: {result['token_usage']}")
            print(f"状态: {result['status']}")

    except Exception as e:
        logger.error(f"Error: {e}")


def example_with_thinking():
    """启用深度思考的示例。"""
    print("\n=== 启用深度思考示例 ===\n")

    token = "your-bearer-token"
    chat_session_id = "your-session-id"
    parent_message_id = 0

    try:
        with DeepSeekClient(token) as client:
            processor = DeepSeekStreamProcessor()

            print("发送消息: 解释一下量子计算的基本原理")
            print("-" * 50)

            for event_data in client.send_message(
                chat_session_id=chat_session_id,
                parent_message_id=parent_message_id,
                prompt="解释一下量子计算的基本原理",
                thinking_enabled=True,  # 启用深度思考
            ):
                processor.process_event(event_data)

            print("\n" + "-" * 50)
            result = processor.get_result()
            print(f"\n完整内容:\n{result['content']}")
            print(f"\nToken 使用: {result['token_usage']}")
            print(f"状态: {result['status']}")

    except Exception as e:
        logger.error(f"Error: {e}")


def example_multi_turn_conversation():
    """多轮对话示例。"""
    print("\n=== 多轮对话示例 ===\n")

    token = "your-bearer-token"
    chat_session_id = "your-session-id"

    messages = [
        "你好",
        "你叫什么名字？",
        "你能做什么？",
    ]

    try:
        with DeepSeekClient(token) as client:
            parent_message_id = 0

            for i, message in enumerate(messages, 1):
                print(f"\n--- 第 {i} 轮对话 ---")
                print(f"用户: {message}")
                print("助手: ", end="", flush=True)

                processor = DeepSeekStreamProcessor()

                for event_data in client.send_message(
                    chat_session_id=chat_session_id,
                    parent_message_id=parent_message_id,
                    prompt=message,
                ):
                    processor.process_event(event_data)

                    # 实时输出
                    if event_data["type"] == "data":
                        data = event_data["data"]
                        if "v" in data and len(data) == 1 and isinstance(data["v"], str):
                            print(data["v"], end="", flush=True)

                print()

                result = processor.get_result()
                # 更新 parent_message_id 用于下一轮对话
                # 注意：这里需要从响应中获取实际的消息 ID
                parent_message_id += 2  # 简化处理，实际应该从响应中获取

    except Exception as e:
        logger.error(f"Error: {e}")


def example_parse_response():
    """响应解析示例。"""
    print("\n=== 响应解析示例 ===\n")

    # 模拟的 SSE 响应
    sse_response = """event: ready
data: {"request_message_id":3,"response_message_id":4,"model_type":"default"}
event: update_session
data: {"updated_at":1779718633.5280628}
data: {"v":{"response":{"message_id":4,"parent_id":3,"model":"","role":"ASSISTANT","thinking_enabled":false,"ban_edit":false,"ban_regenerate":false,"status":"WIP","incomplete_message":null,"accumulated_token_usage":60,"feedback":null,"inserted_at":1779718633.516409,"search_enabled":true,"fragments":[{"id":2,"type":"RESPONSE","content":"你好","references":[],"stage_id":1}],"conversation_mode":"DEFAULT","has_pending_fragment":false,"auto_continue":false,"search_triggered":false}}}
data: {"p":"response/fragments/-1/content","o":"APPEND","v":"呀"}
data: {"v":"！"}
data: {"v":"又"}
data: {"v":"见面"}
data: {"v":"啦"}
data: {"v":"～"}
data: {"v":" 😄"}
data: {"p":"response","o":"BATCH","v":[{"p":"accumulated_token_usage","v":100},{"p":"quasi_status","v":"FINISHED"}]}
data: {"p":"response/status","o":"SET","v":"FINISHED"}
event: update_session
data: {"updated_at":1779718634.038239}
event: close
data: {"click_behavior":"none","auto_resume":false}"""

    processor = DeepSeekStreamProcessor()

    print("解析 SSE 响应:")
    print("-" * 50)

    for line in sse_response.split("\n"):
        if not line.strip():
            continue

        if line.startswith("event: "):
            event_type = line[7:].strip()
            print(f"[事件] {event_type}")

        elif line.startswith("data: "):
            data_str = line[6:].strip()
            try:
                data = json.loads(data_str)
                processor._process_data(data)
                print(f"[数据] {json.dumps(data, ensure_ascii=False)[:100]}...")
            except json.JSONDecodeError:
                print(f"[数据] {data_str[:100]}...")

    print("-" * 50)
    result = processor.get_result()
    print(f"\n解析结果:")
    print(f"内容: {result['content']}")
    print(f"Token 使用: {result['token_usage']}")
    print(f"状态: {result['status']}")


if __name__ == "__main__":
    # 运行示例
    # 注意：需要替换为实际的 token 和会话 ID

    # example_simple_chat()
    # example_with_search()
    # example_with_thinking()
    # example_multi_turn_conversation()
    example_parse_response()
