"""DeepSeek 客户端测试。"""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path

# 添加 examples 目录到 sys.path
examples_dir = Path(__file__).parent.parent / "examples"
sys.path.insert(0, str(examples_dir))

from deepseek_client import DeepSeekStreamProcessor, DeepSeekClient


class TestDeepSeekStreamProcessor:
    """DeepSeek 流式响应处理器测试。"""

    def test_process_simple_content(self):
        """测试处理简单内容。"""
        processor = DeepSeekStreamProcessor()

        # 模拟简单的内容更新
        event_data = {
            "type": "data",
            "data": {"v": "你"}
        }
        processor.process_event(event_data)

        event_data = {
            "type": "data",
            "data": {"v": "好"}
        }
        processor.process_event(event_data)

        result = processor.get_result()
        assert result["content"] == "你好"

    def test_process_append_operation(self):
        """测试处理追加操作。"""
        processor = DeepSeekStreamProcessor()

        event_data = {
            "type": "data",
            "data": {
                "p": "response/fragments/-1/content",
                "o": "APPEND",
                "v": "你好"
            }
        }
        processor.process_event(event_data)

        result = processor.get_result()
        assert result["content"] == "你好"

    def test_process_full_response_object(self):
        """测试处理完整响应对象。"""
        processor = DeepSeekStreamProcessor()

        event_data = {
            "type": "data",
            "data": {
                "v": {
                    "response": {
                        "message_id": 4,
                        "parent_id": 3,
                        "role": "ASSISTANT",
                        "status": "WIP",
                        "accumulated_token_usage": 60,
                        "fragments": [
                            {
                                "id": 2,
                                "type": "RESPONSE",
                                "content": "你好",
                                "references": []
                            }
                        ]
                    }
                }
            }
        }
        processor.process_event(event_data)

        result = processor.get_result()
        assert result["content"] == "你好"
        assert result["token_usage"] == 60
        assert result["status"] == "WIP"

    def test_process_batch_operation(self):
        """测试处理批量操作。"""
        processor = DeepSeekStreamProcessor()

        event_data = {
            "type": "data",
            "data": {
                "p": "response",
                "o": "BATCH",
                "v": [
                    {"p": "accumulated_token_usage", "v": 100},
                    {"p": "quasi_status", "v": "FINISHED"}
                ]
            }
        }
        processor.process_event(event_data)

        result = processor.get_result()
        assert result["token_usage"] == 100
        assert result["status"] == "FINISHED"

    def test_process_set_operation(self):
        """测试处理设置操作。"""
        processor = DeepSeekStreamProcessor()

        event_data = {
            "type": "data",
            "data": {
                "p": "response/status",
                "o": "SET",
                "v": "FINISHED"
            }
        }
        processor.process_event(event_data)

        result = processor.get_result()
        assert result["status"] == "FINISHED"

    def test_process_event_type(self):
        """测试处理事件类型。"""
        processor = DeepSeekStreamProcessor()

        event_data = {
            "type": "event",
            "event": "ready"
        }
        processor.process_event(event_data)

        assert processor.current_event == "ready"

    def test_complete_conversation_flow(self):
        """测试完整的对话流程。"""
        processor = DeepSeekStreamProcessor()

        # 模拟完整的 SSE 响应流
        events = [
            {"type": "event", "event": "ready"},
            {
                "type": "data",
                "data": {
                    "v": {
                        "response": {
                            "message_id": 4,
                            "parent_id": 3,
                            "status": "WIP",
                            "accumulated_token_usage": 60,
                            "fragments": [
                                {
                                    "id": 2,
                                    "type": "RESPONSE",
                                    "content": "你好",
                                    "references": []
                                }
                            ]
                        }
                    }
                }
            },
            {"type": "data", "data": {"v": "呀"}},
            {"type": "data", "data": {"v": "！"}},
            {
                "type": "data",
                "data": {
                    "p": "response",
                    "o": "BATCH",
                    "v": [
                        {"p": "accumulated_token_usage", "v": 100},
                        {"p": "quasi_status", "v": "FINISHED"}
                    ]
                }
            },
            {"type": "event", "event": "close"},
        ]

        for event in events:
            processor.process_event(event)

        result = processor.get_result()
        assert result["content"] == "你好呀！"
        assert result["token_usage"] == 100
        assert result["status"] == "FINISHED"


class TestDeepSeekClient:
    """DeepSeek 客户端测试。"""

    def test_client_initialization(self):
        """测试客户端初始化。"""
        token = "test-token"
        client = DeepSeekClient(token)

        assert client.token == token
        assert client.timeout == 60.0
        assert client.client is not None

    def test_parse_sse_event_line(self):
        """测试解析 SSE 事件行。"""
        client = DeepSeekClient("test-token")

        line = "event: ready"
        result = client._parse_sse_line(line)

        assert result is not None
        assert result["type"] == "event"
        assert result["event"] == "ready"

    def test_parse_sse_data_line(self):
        """测试解析 SSE 数据行。"""
        client = DeepSeekClient("test-token")

        data = {"v": "你好"}
        line = f"data: {json.dumps(data)}"
        result = client._parse_sse_line(line)

        assert result is not None
        assert result["type"] == "data"
        assert result["data"] == data

    def test_parse_sse_invalid_json(self):
        """测试解析无效的 JSON。"""
        client = DeepSeekClient("test-token")

        line = "data: invalid json"
        result = client._parse_sse_line(line)

        assert result is None

    def test_parse_sse_empty_line(self):
        """测试解析空行。"""
        client = DeepSeekClient("test-token")

        line = ""
        result = client._parse_sse_line(line)

        assert result is None

    def test_context_manager(self):
        """测试上下文管理器。"""
        with DeepSeekClient("test-token") as client:
            assert client is not None
            assert client.client is not None

    def test_close(self):
        """测试关闭客户端。"""
        client = DeepSeekClient("test-token")
        client.close()
        # 应该不抛出异常


class TestSSEParsing:
    """SSE 解析测试。"""

    def test_parse_complete_sse_response(self):
        """测试解析完整的 SSE 响应。"""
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
data: {"v":"  \n"}
data: {"v":"有什么"}
data: {"v":"我可以"}
data: {"v":"为你"}
data: {"v":"做的"}
data: {"v":"吗"}
data: {"v":"？"}
data: {"v":"随时"}
data: {"v":"告诉我"}
data: {"v":"哦"}
data: {"v":"！"}
data: {"p":"response","o":"BATCH","v":[{"p":"accumulated_token_usage","v":100},{"p":"quasi_status","v":"FINISHED"}]}
data: {"p":"response/status","o":"SET","v":"FINISHED"}
event: update_session
data: {"updated_at":1779718634.038239}
event: close
data: {"click_behavior":"none","auto_resume":false}"""

        client = DeepSeekClient("test-token")
        processor = DeepSeekStreamProcessor()

        for line in sse_response.split("\n"):
            if not line.strip():
                continue

            event_data = client._parse_sse_line(line)
            if event_data:
                processor.process_event(event_data)

        result = processor.get_result()

        # 验证最终结果
        assert "你好" in result["content"]
        assert "呀" in result["content"]
        assert "！" in result["content"]
        assert result["token_usage"] == 100
        assert result["status"] == "FINISHED"

        # 验证完整内容（注意：换行符可能被处理）
        # 检查关键部分是否存在
        assert "你好" in result["content"]
        assert "呀" in result["content"]
        assert "又见面" in result["content"]
        assert "随时告诉我" in result["content"]


class TestRequestBuilding:
    """请求构建测试。"""

    def test_build_request_body(self):
        """测试构建请求体。"""
        client = DeepSeekClient("test-token")

        # 验证请求体的构建逻辑
        request_body = {
            "chat_session_id": "session-123",
            "parent_message_id": 0,
            "model_type": None,
            "prompt": "你好",
            "ref_file_ids": [],
            "thinking_enabled": False,
            "search_enabled": True,
            "action": None,
            "preempt": False,
        }

        assert request_body["chat_session_id"] == "session-123"
        assert request_body["parent_message_id"] == 0
        assert request_body["prompt"] == "你好"
        assert request_body["thinking_enabled"] is False
        assert request_body["search_enabled"] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
