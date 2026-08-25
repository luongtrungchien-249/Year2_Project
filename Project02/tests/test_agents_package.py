import pytest
from agents import AutonomousAgent, get_system_prompt, ConversationMemory
from app.domain.entities import AgentConfig, StepType
from app.adapters.llm.mock_adapter import MockLLMServiceAdapter

@pytest.mark.asyncio
async def test_autonomous_agent_package_run():
    config = AgentConfig(model="mock")
    mock_llm = MockLLMServiceAdapter()
    
    agent = AutonomousAgent(
        config=config,
        mock_llm_service=mock_llm,
        persona="math"
    )

    # Test stream execution
    steps = []
    async for step in agent.run_stream("Tính biểu thức: 15 * 8 + 40"):
        steps.append(step)

    step_types = [s.step_type for s in steps]
    assert StepType.THOUGHT in step_types
    assert StepType.TOOL_CALL in step_types
    assert StepType.OBSERVATION in step_types
    assert StepType.FINAL_ANSWER in step_types

    # Test single-call execution
    final_answer = await agent.run("Tính: 5 + 5")
    assert "hoàn thành" in final_answer.lower()

def test_system_prompt_builder():
    prompt = get_system_prompt("math", custom_instructions="Trả lời bằng tiếng Việt.")
    assert "SymPy" in prompt
    assert "Trả lời bằng tiếng Việt." in prompt

def test_conversation_memory():
    memory = ConversationMemory(max_messages=2)
    memory.add_user_message("msg 1")
    memory.add_user_message("msg 2")
    memory.add_user_message("msg 3")
    
    messages = memory.get_messages(system_prompt="System Prompt")
    assert len(messages) == 3 # 1 system + 2 recent user messages
    assert messages[0].role.value == "system"
    assert messages[1].content == "msg 2"
    assert messages[2].content == "msg 3"
