import asyncio
from typing import AsyncGenerator, Optional, List
from app.domain.entities import AgentConfig, AgentStep, StepType, TokenUsage, Message, MessageRole
from app.domain.interfaces import ILLMService, ITool
from app.adapters.llm.openai_adapter import AsyncOpenAILLMAdapter
from app.adapters.llm.mock_adapter import MockLLMServiceAdapter
from agents.prompts import get_system_prompt
from agents.memory import ConversationMemory
from agents.tools_wrapper import AgentToolsManager
from app.core.telemetry import logger, ExecutionSpan

class AutonomousAgent:
    """
    Unified Autonomous Agent Core.
    Encapsulates ReAct reasoning, Native Function Calling, memory management, and streaming.
    """
    def __init__(
        self,
        llm_service: Optional[ILLMService] = None,
        mock_llm_service: Optional[ILLMService] = None,
        config: Optional[AgentConfig] = None,
        tools_manager: Optional[AgentToolsManager] = None,
        persona: str = "default",
        custom_instructions: str = "",
        max_iterations: int = 6
    ):
        self.llm_service = llm_service or AsyncOpenAILLMAdapter()
        self.mock_llm_service = mock_llm_service or MockLLMServiceAdapter()
        self.config = config or AgentConfig()
        self.tools_manager = tools_manager or AgentToolsManager()
        self.system_prompt = get_system_prompt(persona, custom_instructions)
        self.memory = ConversationMemory()
        self.max_iterations = max_iterations

    def set_persona(self, persona: str, custom_instructions: str = "") -> None:
        self.system_prompt = get_system_prompt(persona, custom_instructions)

    def add_tool(self, tool: ITool) -> None:
        self.tools_manager.register_tool(tool)

    def _select_llm(self) -> ILLMService:
        if self.config.model == "mock" or self.config.api_key == "mock" or (self.config.base_url and "mock" in self.config.base_url.lower()):
            return self.mock_llm_service
        return self.llm_service

    async def run(self, user_query: str) -> str:
        """
        Synchronously completes the agent execution and returns the final answer string.
        """
        final_answer = ""
        async for step in self.run_stream(user_query):
            if step.step_type == StepType.FINAL_ANSWER:
                final_answer = step.content
        return final_answer or "Không tìm thấy câu trả lời cuối cùng."

    async def run_stream(self, user_query: str) -> AsyncGenerator[AgentStep, None]:
        """
        Executes the agent loop and yields AgentStep events (Thought, Tool Call, Observation, Final Answer).
        """
        active_llm = self._select_llm()
        tools = self.tools_manager.get_all_tools()

        # Update user message in memory
        self.memory.add_user_message(user_query)
        messages = self.memory.get_messages(system_prompt=self.system_prompt)

        iteration = 0
        total_tokens = TokenUsage()

        with ExecutionSpan("AutonomousAgentExecution", {"model": self.config.model}):
            while iteration < self.max_iterations:
                iteration += 1
                logger.info(f"Agent Loop Iteration: {iteration}/{self.max_iterations}")

                try:
                    llm_response = await active_llm.generate(
                        messages=messages,
                        config=self.config,
                        tools=tools
                    )
                except Exception as e:
                    logger.error(f"Agent LLM Call Failed: {e}")
                    yield AgentStep(
                        step_type=StepType.ERROR,
                        content=f"Lỗi kết nối LLM: {str(e)}",
                        metadata={"iteration": iteration}
                    )
                    yield AgentStep(
                        step_type=StepType.FINAL_ANSWER,
                        content=f"Đã xảy ra lỗi khi trao đổi với mô hình AI: {str(e)}"
                    )
                    return

                # Accumulate tokens
                total_tokens.input_tokens += llm_response.usage.input_tokens
                total_tokens.output_tokens += llm_response.usage.output_tokens
                total_tokens.total_tokens += llm_response.usage.total_tokens

                # Yield thought if present
                if llm_response.content:
                    yield AgentStep(
                        step_type=StepType.THOUGHT,
                        content=llm_response.content,
                        metadata={"iteration": iteration, "tokens": llm_response.usage.model_dump()}
                    )

                # Check for Tool Calls
                if llm_response.tool_calls:
                    # Append assistant message with tool calls
                    assistant_msg = Message(
                        role=MessageRole.ASSISTANT,
                        content=llm_response.content or "",
                        tool_calls=llm_response.tool_calls
                    )
                    messages.append(assistant_msg)
                    self.memory.add_message(assistant_msg)

                    for tool_call in llm_response.tool_calls:
                        t_name = tool_call.function.name
                        t_args = tool_call.function.arguments

                        yield AgentStep(
                            step_type=StepType.TOOL_CALL,
                            content=f"Gọi công cụ: {t_name}",
                            metadata={"tool": t_name, "arguments": t_args, "id": tool_call.id}
                        )

                        # Execute tool
                        observation = await self.tools_manager.execute(t_name, t_args)

                        yield AgentStep(
                            step_type=StepType.OBSERVATION,
                            content=observation,
                            metadata={"tool": t_name, "id": tool_call.id}
                        )

                        tool_msg = Message(
                            role=MessageRole.TOOL,
                            name=t_name,
                            tool_call_id=tool_call.id,
                            content=observation
                        )
                        messages.append(tool_msg)
                        self.memory.add_message(tool_msg)
                else:
                    # Final answer reached
                    final_content = llm_response.content or "Nhiệm vụ đã hoàn thành."
                    yield AgentStep(
                        step_type=StepType.FINAL_ANSWER,
                        content=final_content,
                        metadata={
                            "total_iterations": iteration,
                            "token_usage": total_tokens.model_dump()
                        }
                    )
                    return

            # Max iterations reached
            yield AgentStep(
                step_type=StepType.FINAL_ANSWER,
                content="Đã đạt giới hạn số vòng lặp tối đa mà chưa hoàn thành nhiệm vụ.",
                metadata={"total_iterations": iteration, "token_usage": total_tokens.model_dump()}
            )
