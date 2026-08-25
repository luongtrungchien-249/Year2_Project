import json
import re
from typing import List, AsyncGenerator, Optional
from app.domain.entities import Message, AgentConfig, LLMResponse, ToolCallPayload, FunctionCall, TokenUsage
from app.domain.interfaces import ILLMService, ITool

class MockLLMServiceAdapter(ILLMService):
    """
    Decoupled Mock LLM Service for Offline & CI/CD deterministic testing.
    Simulates Native Tool Calls based on intent analysis.
    """
    async def generate(
        self,
        messages: List[Message],
        config: AgentConfig,
        tools: Optional[List[ITool]] = None
    ) -> LLMResponse:
        # Inspect the last user message and history
        last_message = messages[-1] if messages else Message(role="user", content="")
        
        # Check if the last message was a tool execution result (role == tool)
        tool_results = [m for m in messages if m.role.value == "tool"]
        if tool_results:
            last_tool_res = tool_results[-1]
            return LLMResponse(
                content=f"Dựa trên kết quả thực thi công cụ: '{last_tool_res.content}', tôi đã hoàn thành yêu cầu của bạn một cách chính xác.",
                tool_calls=None,
                usage=TokenUsage(input_tokens=15, output_tokens=25, total_tokens=40)
            )

        # First turn: analyze query to trigger tool calls
        user_query = ""
        for m in reversed(messages):
            if m.role.value == "user" and m.content:
                user_query = m.content
                break

        query_lower = user_query.lower()
        tool_calls = None
        content = ""

        if any(w in query_lower for w in ["tính", "cộng", "trừ", "nhân", "chia", "calculate", "+", "*"]):
            # Extract expression
            math_expr = re.sub(r'[^0-9+\-*/().\s]', '', user_query).strip() or "25 * 4 + 100"
            tool_calls = [
                ToolCallPayload(
                    id="call_math_01",
                    type="function",
                    function=FunctionCall(
                        name="calculate",
                        arguments=json.dumps({"expression": math_expr})
                    )
                )
            ]
            content = f"Tôi sẽ thực hiện tính toán biểu thức {math_expr}."

        elif any(w in query_lower for w in ["liệt kê", "danh sách", "file", "thư mục", "list"]):
            tool_calls = [
                ToolCallPayload(
                    id="call_list_01",
                    type="function",
                    function=FunctionCall(
                        name="list_directory",
                        arguments=json.dumps({"path": "."})
                    )
                )
            ]
            content = "Tôi sẽ kiểm tra danh sách file trong thư mục sandbox an toàn."

        elif any(w in query_lower for w in ["ghi", "tạo file", "write", "lưu"]):
            filename = "report.txt"
            tool_calls = [
                ToolCallPayload(
                    id="call_write_01",
                    type="function",
                    function=FunctionCall(
                        name="write_file",
                        arguments=json.dumps({
                            "filename": filename,
                            "content": "Nội dung báo cáo tự động từ AI Production Engine."
                        })
                    )
                )
            ]
            content = f"Tôi sẽ ghi nội dung vào file sandbox '{filename}'."

        elif any(w in query_lower for w in ["đọc", "xem file", "read"]):
            tool_calls = [
                ToolCallPayload(
                    id="call_read_01",
                    type="function",
                    function=FunctionCall(
                        name="read_file",
                        arguments=json.dumps({"filename": "report.txt"})
                    )
                )
            ]
            content = "Tôi sẽ đọc nội dung file từ sandbox an toàn."

        else:
            content = "Xin chào! Tôi là AI Agent hoạt động ở chế độ Offline Mock. Toàn bộ kiến trúc AI Production của bạn đang vận hành hoàn hảo!"

        return LLMResponse(
            content=content,
            tool_calls=tool_calls,
            usage=TokenUsage(input_tokens=20, output_tokens=30, total_tokens=50)
        )

    async def generate_stream(
        self,
        messages: List[Message],
        config: AgentConfig
    ) -> AsyncGenerator[str, None]:
        res = await self.generate(messages, config)
        yield res.content or "Mock Response."
