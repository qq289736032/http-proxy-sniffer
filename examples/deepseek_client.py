"""DeepSeek API 客户端示例。

基于抓包分析的 DeepSeek 网页版 API 客户端实现。
"""

import json
import logging
from typing import Optional, Dict, Any, Iterator
import httpx

logger = logging.getLogger(__name__)


class DeepSeekClient:
    """DeepSeek API 客户端。"""

    BASE_URL = "https://chat.deepseek.com/api/v0"
    COMPLETION_ENDPOINT = "/chat/completion"

    def __init__(self, token: str, timeout: float = 60.0):
        """初始化客户端。

        Args:
            token: Bearer token（从浏览器获取）
            timeout: 请求超时时间（秒）
        """
        self.token = token
        self.timeout = timeout
        self.client = httpx.Client(
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            timeout=timeout
        )

    def send_message(
        self,
        chat_session_id: str,
        parent_message_id: int,
        prompt: str,
        model_type: Optional[str] = None,
        thinking_enabled: bool = False,
        search_enabled: bool = True,
        ref_file_ids: Optional[list] = None,
        action: Optional[str] = None,
        preempt: bool = False,
    ) -> Iterator[Dict[str, Any]]:
        """发送消息并获取流式响应。

        Args:
            chat_session_id: 聊天会话 ID
            parent_message_id: 父消息 ID
            prompt: 用户输入的提示词
            model_type: 模型类型（None 表示使用默认模型）
            thinking_enabled: 是否启用深度思考
            search_enabled: 是否启用网络搜索
            ref_file_ids: 引用的文件 ID 列表
            action: 操作类型
            preempt: 是否抢占（中断之前的请求）

        Yields:
            解析后的事件数据字典
        """
        request_body = {
            "chat_session_id": chat_session_id,
            "parent_message_id": parent_message_id,
            "model_type": model_type,
            "prompt": prompt,
            "ref_file_ids": ref_file_ids or [],
            "thinking_enabled": thinking_enabled,
            "search_enabled": search_enabled,
            "action": action,
            "preempt": preempt,
        }

        logger.info(f"Sending message to session {chat_session_id}")
        logger.debug(f"Request body: {json.dumps(request_body, ensure_ascii=False)}")

        url = f"{self.BASE_URL}{self.COMPLETION_ENDPOINT}"

        with self.client.stream("POST", url, json=request_body) as response:
            if response.status_code != 200:
                logger.error(f"API error: {response.status_code}")
                logger.error(f"Response: {response.text}")
                raise Exception(f"API error: {response.status_code}")

            # 处理 SSE 流式响应
            for line in response.iter_lines():
                if not line.strip():
                    continue

                # 解析事件
                event_data = self._parse_sse_line(line)
                if event_data:
                    yield event_data

    def _parse_sse_line(self, line: str) -> Optional[Dict[str, Any]]:
        """解析 SSE 行。

        Args:
            line: SSE 行

        Returns:
            解析后的事件数据，如果无法解析则返回 None
        """
        if line.startswith("event: "):
            event_type = line[7:].strip()
            return {"type": "event", "event": event_type}

        elif line.startswith("data: "):
            data_str = line[6:].strip()
            try:
                data = json.loads(data_str)
                return {"type": "data", "data": data}
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse JSON: {data_str}")
                return None

        return None

    def close(self):
        """关闭客户端。"""
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class DeepSeekStreamProcessor:
    """DeepSeek 流式响应处理器。"""

    def __init__(self):
        """初始化处理器。"""
        self.current_event = None
        self.current_data = None
        self.message_content = ""
        self.token_usage = 0
        self.status = None

    def process_event(self, event_data: Dict[str, Any]) -> None:
        """处理事件。

        Args:
            event_data: 事件数据
        """
        if event_data["type"] == "event":
            self.current_event = event_data["event"]
            logger.debug(f"Event: {self.current_event}")

        elif event_data["type"] == "data":
            data = event_data["data"]
            self._process_data(data)

    def _process_data(self, data: Dict[str, Any]) -> None:
        """处理数据。

        Args:
            data: 数据字典
        """
        # 类型 A：完整响应对象
        if "v" in data and isinstance(data["v"], dict) and "response" in data["v"]:
            response = data["v"]["response"]
            self._extract_response_info(response)

        # 类型 B：内容追加
        elif "p" in data and "o" in data and data["o"] == "APPEND":
            if "v" in data:
                self.message_content += str(data["v"])
                logger.debug(f"Appended: {data['v']}")

        # 类型 C：值更新（简化格式）
        elif "v" in data and len(data) == 1:
            self.message_content += str(data["v"])
            logger.debug(f"Updated: {data['v']}")

        # 类型 D：批量操作
        elif "p" in data and "o" in data and data["o"] == "BATCH":
            if "v" in data and isinstance(data["v"], list):
                for op in data["v"]:
                    if "p" in op and "v" in op:
                        if op["p"] == "accumulated_token_usage":
                            self.token_usage = op["v"]
                        elif op["p"] == "quasi_status":
                            self.status = op["v"]

        # 类型 E：状态设置
        elif "p" in data and "o" in data and data["o"] == "SET":
            if data["p"] == "response/status":
                self.status = data["v"]
                logger.debug(f"Status: {self.status}")

    def _extract_response_info(self, response: Dict[str, Any]) -> None:
        """提取响应信息。

        Args:
            response: 响应对象
        """
        if "accumulated_token_usage" in response:
            self.token_usage = response["accumulated_token_usage"]

        if "status" in response:
            self.status = response["status"]

        if "fragments" in response:
            for fragment in response["fragments"]:
                if fragment.get("type") == "RESPONSE" and "content" in fragment:
                    self.message_content = fragment["content"]

    def get_result(self) -> Dict[str, Any]:
        """获取处理结果。

        Returns:
            包含消息内容、token 使用数和状态的字典
        """
        return {
            "content": self.message_content,
            "token_usage": self.token_usage,
            "status": self.status,
        }


def main():
    """示例使用。"""
    import os

    # 从环境变量获取 token
    token = os.environ.get("DEEPSEEK_TOKEN")
    if not token:
        print("Error: DEEPSEEK_TOKEN environment variable not set")
        return

    # 示例会话 ID 和消息 ID（需要从实际会话中获取）
    chat_session_id = "your-session-id"
    parent_message_id = 0

    # 创建客户端
    with DeepSeekClient(token) as client:
        # 创建处理器
        processor = DeepSeekStreamProcessor()

        # 发送消息
        try:
            for event_data in client.send_message(
                chat_session_id=chat_session_id,
                parent_message_id=parent_message_id,
                prompt="你好，请介绍一下你自己",
                thinking_enabled=False,
                search_enabled=True,
            ):
                processor.process_event(event_data)

            # 获取结果
            result = processor.get_result()
            print(f"\n=== 结果 ===")
            print(f"内容: {result['content']}")
            print(f"Token 使用: {result['token_usage']}")
            print(f"状态: {result['status']}")

        except Exception as e:
            logger.error(f"Error: {e}")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s"
    )
    main()
