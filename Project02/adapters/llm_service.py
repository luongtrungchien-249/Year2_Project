import re
import time
import logging
from typing import List, Dict, Any, Generator
from openai import OpenAI, APIError, APITimeoutError, RateLimitError
from domain.entities import Message, AgentConfig
from domain.interfaces import ILLMService

logger = logging.getLogger("LLMServiceAdapter")

class LLMServiceAdapter(ILLMService):
    """
    Interface Adapter: Implements ILLMService to interact with the OpenAI API.
    Supports standard OpenAI as well as OpenAI-compatible local servers (Ollama, LM Studio).
    Includes a local simulation mode for offline testing.
    """
    def _get_client(self, config: AgentConfig) -> OpenAI:
        api_key = config.api_key or "local-development"
        if config.base_url:
            return OpenAI(api_key=api_key, base_url=config.base_url)
        return OpenAI(api_key=api_key)

    def _estimate_tokens(self, text: str, model: str) -> int:
        """
        Estimate tokens. Uses tiktoken if available, otherwise falls back to character heuristic.
        """
        try:
            import tiktoken
            try:
                encoding = tiktoken.encoding_for_model(model)
            except KeyError:
                encoding = tiktoken.get_encoding("cl100k_base")
            return len(encoding.encode(text))
        except ImportError:
            return max(1, len(text) // 4)

    def _count_message_tokens(self, messages: List[Message], model: str) -> int:
        total = 0
        for m in messages:
            total += self._estimate_tokens(m.content, model)
            total += 4
        return total + 2

    def chat(self, messages: List[Message], config: AgentConfig) -> Dict[str, Any]:
        """
        Executes a synchronous chat request. Supports local Mock Simulation for offline testing.
        """
        # --- Local Mock Simulation Mode ---
        if config.model == "mock" or config.api_key == "mock" or "mock" in config.base_url.lower():
            logger.info("Executing LLM in Local Mock Simulation Mode")
            user_msg = messages[-1].content
            
            # Simple simulation parser based on what is in user_msg
            content = ""
            
            # If the LLM has already run the tool, we will see "Observation:" in the react history
            observation_match = re.search(r"Observation:\s*(.*)", user_msg, re.DOTALL | re.IGNORECASE)
            
            if observation_match:
                # Turn 2: Provide Final Answer using tool output
                obs_val = observation_match.group(1).strip()
                content = f"Thought: Tôi đã nhận được kết quả xử lý từ công cụ: {obs_val}. Tôi sẽ trả về kết quả cuối cùng cho người dùng.\nFinal Answer: Kết quả thực hiện công cụ của Agent: {obs_val}."
            else:
                # Turn 1: Analyze user request to call a tool
                query_lower = user_msg.lower()
                if "tính" in query_lower or "cộng" in query_lower or "trừ" in query_lower or "nhân" in query_lower or "chia" in query_lower or "calculate" in query_lower or any(char in query_lower for char in ["+", "*", "/"]):
                    # Extract math expression
                    math_expr = re.sub(r'[^0-9+\-*/().\s]', '', user_msg)
                    if not math_expr.strip():
                        math_expr = "15 * 8 + 40"
                    content = f"Thought: Người dùng muốn giải biểu thức toán học. Tôi sẽ gọi công cụ calculate để giải.\nAction: calculate:{math_expr.strip()}"
                elif "liệt kê" in query_lower or "file" in query_lower or "thư mục" in query_lower or "list" in query_lower:
                    content = "Thought: Người dùng muốn xem danh sách các file trong thư mục. Tôi sẽ gọi công cụ list_directory.\nAction: list_directory:."
                elif "tạo" in query_lower or "ghi" in query_lower or "write" in query_lower:
                    filename = "note.txt"
                    if "task_notes.txt" in query_lower:
                        filename = "task_notes.txt"
                    content = f"Thought: Yêu cầu ghi file từ người dùng. Tôi sẽ gọi công cụ write_local_file.\nAction: write_local_file:{filename},Nội dung ghi chép tự động từ Mock Agent."
                elif "đọc" in query_lower or "read" in query_lower:
                    filename = "note.txt"
                    if "task_notes.txt" in query_lower:
                        filename = "task_notes.txt"
                    content = f"Thought: Yêu cầu đọc file từ người dùng. Tôi sẽ gọi công cụ read_local_file.\nAction: read_local_file:{filename}"
                else:
                    # Direct response
                    content = "Thought: Yêu cầu này có thể trả lời trực tiếp mà không cần công cụ nào.\nFinal Answer: Chào bạn! Tôi là Mock Agent hoạt động ngoại tuyến. Hệ thống Clean Architecture của bạn đang chạy tốt!"
            
            return {
                "content": content,
                "usage": {
                    "input_tokens": 10,
                    "output_tokens": 15,
                    "total_tokens": 25
                }
            }
        
        # --- Normal OpenAI API Call Mode ---
        client = self._get_client(config)
        api_messages = [m.to_dict() for m in messages]
        
        logger.info(f"Calling LLM adapter ({config.model})")
        
        retries = 3
        last_exception = None
        
        for attempt in range(1, retries + 1):
            try:
                response = client.chat.completions.create(
                    model=config.model,
                    messages=api_messages,
                    temperature=config.temperature,
                    max_tokens=config.max_tokens,
                    timeout=30.0
                )
                content = response.choices[0].message.content or ""
                in_tokens = self._count_message_tokens(messages, config.model)
                out_tokens = self._estimate_tokens(content, config.model)
                
                return {
                    "content": content,
                    "usage": {
                        "input_tokens": in_tokens,
                        "output_tokens": out_tokens,
                        "total_tokens": in_tokens + out_tokens
                    }
                }
            except APITimeoutError as e:
                logger.warning(f"Timeout on attempt {attempt}: {e}")
                last_exception = e
                time.sleep(2 ** attempt)
            except RateLimitError as e:
                logger.warning(f"Rate limit on attempt {attempt}: {e}")
                last_exception = e
                time.sleep(3 ** attempt)
            except APIError as e:
                logger.error(f"OpenAI API Error: {e}")
                raise e
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                raise e

        if last_exception:
            raise last_exception

    def chat_stream(self, messages: List[Message], config: AgentConfig) -> Generator[str, None, None]:
        """
        Executes a streaming chat request yielding tokens as they arrive.
        """
        if config.model == "mock" or config.api_key == "mock" or "mock" in config.base_url.lower():
            response = self.chat(messages, config)
            yield response["content"]
            return
            
        client = self._get_client(config)
        api_messages = [m.to_dict() for m in messages]
        
        response = client.chat.completions.create(
            model=config.model,
            messages=api_messages,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            timeout=30.0,
            stream=True
        )
        
        for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

