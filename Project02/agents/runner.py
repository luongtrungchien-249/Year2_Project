import asyncio
from agents.core_agent import AutonomousAgent
from app.domain.entities import AgentConfig, StepType

async def main():
    print("==========================================================")
    print("⚡ AI AGENT PLATFORM - INTERACTIVE CLI CONSOLE")
    print("Gõ 'exit' hoặc 'quit' để thoát.")
    print("==========================================================")

    # Initialize agent with Mock mode or default
    config = AgentConfig(model="mock")
    agent = AutonomousAgent(config=config)

    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit", "q"):
                print("Tạm biệt!")
                break

            print("\n🤖 Agent is thinking...")
            async for step in agent.run_stream(user_input):
                if step.step_type == StepType.THOUGHT:
                    print(f"  💭 [Thought]: {step.content}")
                elif step.step_type == StepType.TOOL_CALL:
                    print(f"  ⚙️ [Action]: {step.metadata.get('tool')} ({step.metadata.get('arguments')})")
                elif step.step_type == StepType.OBSERVATION:
                    print(f"  👁️ [Observation]: {step.content}")
                elif step.step_type == StepType.FINAL_ANSWER:
                    print(f"\n🎯 [Final Answer]:\n{step.content}\n")
                elif step.step_type == StepType.ERROR:
                    print(f"  ⚠️ [Error]: {step.content}")

        except KeyboardInterrupt:
            print("\nĐã hủy lệnh.")
            break
        except Exception as e:
            print(f"\nLỗi: {e}")

if __name__ == "__main__":
    asyncio.run(main())
