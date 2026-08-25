import pytest
from app.domain.entities import AgentConfig, StepType
from app.adapters.tools.registry import create_default_tool_registry
from app.adapters.llm.mock_adapter import MockLLMServiceAdapter
from app.usecases.async_agent_engine import AsyncAgentEngine

@pytest.mark.asyncio
async def test_agent_engine_math_flow():
    mock_llm = MockLLMServiceAdapter()
    tool_registry = create_default_tool_registry()
    engine = AsyncAgentEngine(
        llm_service=mock_llm,
        mock_llm_service=mock_llm,
        tool_registry=tool_registry
    )

    config = AgentConfig(model="mock")
    steps = []

    async for step in engine.execute("Tính giúp tôi biểu thức 25 * 4 + 100", config):
        steps.append(step)

    # Validate step sequences
    step_types = [s.step_type for s in steps]
    assert StepType.THOUGHT in step_types
    assert StepType.TOOL_CALL in step_types
    assert StepType.OBSERVATION in step_types
    assert StepType.FINAL_ANSWER in step_types

    # Validate final answer
    final_step = next(s for s in steps if s.step_type == StepType.FINAL_ANSWER)
    assert "200" in [s.content for s in steps if s.step_type == StepType.OBSERVATION][0]
    assert "hoàn thành" in final_step.content

@pytest.mark.asyncio
async def test_agent_engine_direct_response():
    mock_llm = MockLLMServiceAdapter()
    tool_registry = create_default_tool_registry()
    engine = AsyncAgentEngine(
        llm_service=mock_llm,
        mock_llm_service=mock_llm,
        tool_registry=tool_registry
    )

    config = AgentConfig(model="mock")
    steps = []

    async for step in engine.execute("Xin chào bạn!", config):
        steps.append(step)

    final_step = next(s for s in steps if s.step_type == StepType.FINAL_ANSWER)
    assert "Offline Mock" in final_step.content
