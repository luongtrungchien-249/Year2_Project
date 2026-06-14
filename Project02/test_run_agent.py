import unittest
from typing import List, Dict, Any, Generator
from domain.entities import Message, AgentConfig, AgentStep
from domain.interfaces import ILLMService, ITool
from usecases.run_agent import RunAgentUseCase

class MockLLMService(ILLMService):
    """
    Mock LLM service that simulates LLM completions for testing the ReAct loop.
    """
    def __init__(self, responses: List[str]):
        self.responses = responses
        self.call_count = 0

    def chat(self, messages: List[Message], config: AgentConfig) -> Dict[str, Any]:
        if self.call_count < len(self.responses):
            content = self.responses[self.call_count]
            self.call_count += 1
        else:
            content = "Final Answer: No more mock responses."
        
        return {
            "content": content,
            "usage": {
                "input_tokens": 10,
                "output_tokens": 10,
                "total_tokens": 20
            }
        }

    def chat_stream(self, messages: List[Message], config: AgentConfig) -> Generator[str, None, None]:
        yield self.chat(messages, config)["content"]


class MockTool(ITool):
    """
    Mock Tool for verifying tool execution inside ReAct loop.
    """
    def __init__(self, name: str, mock_output: str):
        self._name = name
        self._mock_output = mock_output
        self.called_with = None

    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return f"Mock tool {self._name}"

    def execute(self, argument: str) -> str:
        self.called_with = argument
        return self._mock_output


class TestRunAgentUseCase(unittest.TestCase):
    def test_react_loop_successful_resolution(self):
        # Arrange: Simulating LLM outputs where it first calls a tool, gets observation, and then answers.
        mock_llm_responses = [
            "Thought: I need to calculate 2 + 2\nAction: math_tool:2 + 2",
            "Thought: I got the calculation result. It is 4.\nFinal Answer: The result is 4."
        ]
        llm_service = MockLLMService(mock_llm_responses)
        math_tool = MockTool("math_tool", "4")
        
        use_case = RunAgentUseCase(llm_service, [math_tool])
        config = AgentConfig()
        
        # Act
        steps = list(use_case.execute("Solve 2 + 2", config))
        
        # Assert
        self.assertEqual(len(steps), 5)
        
        # Step 1: Thought 1
        self.assertEqual(steps[0].step_type, "thought")
        self.assertIn("I need to calculate 2 + 2", steps[0].content)
        
        # Step 2: Action
        self.assertEqual(steps[1].step_type, "action")
        self.assertEqual(steps[1].metadata.get("tool"), "math_tool")
        self.assertEqual(steps[1].metadata.get("argument"), "2 + 2")
        
        # Step 3: Observation
        self.assertEqual(steps[2].step_type, "observation")
        self.assertEqual(steps[2].content, "4")
        self.assertEqual(math_tool.called_with, "2 + 2")
        
        # Step 4: Thought 2
        self.assertEqual(steps[3].step_type, "thought")
        self.assertIn("I got the calculation result", steps[3].content)

        # Step 5: Final Answer
        self.assertEqual(steps[4].step_type, "final_answer")
        self.assertEqual(steps[4].content, "The result is 4.")

    def test_direct_answer_without_tools(self):
        # Arrange
        mock_llm_responses = [
            "Thought: I can answer directly.\nFinal Answer: Hello user!"
        ]
        llm_service = MockLLMService(mock_llm_responses)
        use_case = RunAgentUseCase(llm_service, [])
        config = AgentConfig()
        
        # Act
        steps = list(use_case.execute("Hi", config))
        
        # Assert
        self.assertEqual(len(steps), 2)
        self.assertEqual(steps[0].step_type, "thought")
        self.assertEqual(steps[1].step_type, "final_answer")
        self.assertEqual(steps[1].content, "Hello user!")

if __name__ == '__main__':
    unittest.main()
