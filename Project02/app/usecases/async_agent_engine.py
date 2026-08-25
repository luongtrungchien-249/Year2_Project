import asyncio
from typing import AsyncGenerator, List, Optional
from app.domain.entities import (
    Message,
    MessageRole,
    AgentConfig,
    AgentStep,
    StepType,
    TokenUsage
)
from app.domain.interfaces import ILLMService
from app.adapters.tools.registry import ToolRegistry
from app.core.telemetry import logger, ExecutionSpan

class AsyncAgentEngine:
    """
    Production-Grade Async ReAct & Native Tool Calling Orchestrator.
    Employs native Function Calling, parallel tool execution, and token observability.
    """
    def __init__(
        self,
        llm_service: ILLMService,
        tool_registry: ToolRegistry,
        mock_llm_service: Optional[ILLMService] = None
    ):
        self.llm_service = llm_service
        self.mock_llm_service = mock_llm_service
        self.tool_registry = tool_registry

    def _select_llm_service(self, config: AgentConfig) -> ILLMService:
        if config.model == "mock" or config.api_key == "mock" or (config.base_url and "mock" in config.base_url.lower()):
            if self.mock_llm_service:
                return self.mock_llm_service
        return self.llm_service

    def _build_system_prompt(self) -> str:
        return (
            "You are a Senior Autonomous AI Assistant operating inside a secure production environment. "
            "You help users solve problems with high precision, logical step-by-step reasoning, "
            "and safe tool execution. When invoking tools, ensure you use the provided parameters accurately."
        )

    async def execute(
        self,
        user_query: str,
        config: AgentConfig,
        history: Optional[List[Message]] = None,
        max_iterations: int = 6
    ) -> AsyncGenerator[AgentStep, None]:
        """
        Executes the agent loop asynchronously, yielding AgentStep events for SSE streaming.
        """
        active_llm = self._select_llm_service(config)
        registered_tools = self.tool_registry.get_all()

        # Build context messages
        messages: List[Message] = [
            Message(role=MessageRole.SYSTEM, content=self._build_system_prompt())
        ]
        if history:
            messages.extend(history)
        messages.append(Message(role=MessageRole.USER, content=user_query))

        iteration = 0
        total_token_usage = TokenUsage()

        with ExecutionSpan("AgentTrajectory", {"model": config.model, "query": user_query[:50]}):
            while iteration < max_iterations:
                iteration += 1
                logger.info(f"Agent Loop Iteration {iteration}/{max_iterations}")

                # Call LLM
                try:
                    llm_response = await active_llm.generate(
                        messages=messages,
                        config=config,
                        tools=registered_tools
                    )
                except Exception as e:
                    logger.error(f"LLM Invocation Failed: {e}")
                    yield AgentStep(
                        step_type=StepType.ERROR,
                        content=f"LLM Gateway Error: {str(e)}",
                        metadata={"iteration": iteration}
                    )
                    yield AgentStep(
                        step_type=StepType.FINAL_ANSWER,
                        content=f"An error occurred while communicating with the AI Model: {str(e)}"
                    )
                    return

                # Accumulate tokens
                total_token_usage.input_tokens += llm_response.usage.input_tokens
                total_token_usage.output_tokens += llm_response.usage.output_tokens
                total_token_usage.total_tokens += llm_response.usage.total_tokens

                # Yield thought / explanation if present
                if llm_response.content:
                    yield AgentStep(
                        step_type=StepType.THOUGHT,
                        content=llm_response.content,
                        metadata={"iteration": iteration, "usage": llm_response.usage.model_dump()}
                    )

                # Check if LLM requested Tool Calls
                if llm_response.tool_calls:
                    # Append assistant message with tool calls to conversation history
                    assistant_msg = Message(
                        role=MessageRole.ASSISTANT,
                        content=llm_response.content or "",
                        tool_calls=llm_response.tool_calls
                    )
                    messages.append(assistant_msg)

                    # Execute all tool calls asynchronously
                    for tool_call in llm_response.tool_calls:
                        tool_name = tool_call.function.name
                        tool_args = tool_call.function.arguments

                        yield AgentStep(
                            step_type=StepType.TOOL_CALL,
                            content=f"Executing Tool: {tool_name}",
                            metadata={
                                "tool_call_id": tool_call.id,
                                "tool": tool_name,
                                "arguments": tool_args
                            }
                        )

                        # Execute tool
                        observation = await self.tool_registry.execute_tool(tool_name, tool_args)

                        yield AgentStep(
                            step_type=StepType.OBSERVATION,
                            content=observation,
                            metadata={"tool_call_id": tool_call.id, "tool": tool_name}
                        )

                        # Append tool response message to conversation history
                        messages.append(
                            Message(
                                role=MessageRole.TOOL,
                                name=tool_name,
                                tool_call_id=tool_call.id,
                                content=observation
                            )
                        )
                else:
                    # No tool calls: LLM reached final answer
                    final_text = llm_response.content or "Task completed."
                    yield AgentStep(
                        step_type=StepType.FINAL_ANSWER,
                        content=final_text,
                        metadata={
                            "total_iterations": iteration,
                            "token_usage": total_token_usage.model_dump()
                        }
                    )
                    return

            # Exceeded max iterations
            yield AgentStep(
                step_type=StepType.FINAL_ANSWER,
                content="Reached maximum execution steps limit without completing the task.",
                metadata={"total_iterations": iteration, "token_usage": total_token_usage.model_dump()}
            )
