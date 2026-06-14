import re
import logging
from typing import Generator, List, Dict, Any
from domain.entities import Message, AgentConfig, AgentStep
from domain.interfaces import ILLMService, ITool

logger = logging.getLogger("RunAgentUseCase")

class RunAgentUseCase:
    """
    Application Use Case: Executes the ReAct Agent loop.
    Deploys Dependency Inversion by relying solely on interfaces (ILLMService, ITool).
    """
    def __init__(self, llm_service: ILLMService, tools: List[ITool]):
        self.llm_service = llm_service
        self.tools = {t.name: t for t in tools}
        self.system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        tool_desc = ""
        for name, tool in self.tools.items():
            tool_desc += f"- {name}: {tool.description}\n"

        return f"""You are an advanced AI Agent designed by Antigravity, running locally.
You help users solve problems by thinking step-by-step and calling tools when necessary.

You operate in a strict ReAct loop (Thought -> Action -> Observation).
For each turn of reasoning, you MUST follow this exact format:

Thought: [Describe your reasoning process and what you need to do next]
Action: [tool_name]:[tool_argument]

After you output "Action: tool_name:tool_argument", the system will execute the tool and provide you the output in the format:
Observation: [result of tool execution]

You then continue thinking and can choose to run more tools.
When you are ready to answer the user, output:

Thought: [I now have the final answer]
Final Answer: [Your complete, helpful response to the user]

STRICT RULES:
1. You have access ONLY to these tools:
{tool_desc}
2. Your "Action" statement must be on a new line and match the format exactly: "Action: tool_name:argument"
3. Do NOT invent tool names. Use only registered tools.
4. Do NOT output "Observation:". The system will provide it.
5. If a tool doesn't require arguments or has optional arguments, pass empty string (e.g. Action: list_directory:)
6. Keep your reasoning concise and logical.
"""

    def execute(self, user_query: str, config: AgentConfig, history: List[Message] = None) -> Generator[AgentStep, None, None]:
        """
        Executes the ReAct loop and yields AgentStep entities representing thoughts, actions, observations, and answers.
        """
        # Set up system message
        messages = [Message("system", self.system_prompt)]
        
        # Append message history
        if history:
            messages.extend(history)
            
        messages.append(Message("user", user_query))
        
        max_iterations = 6
        iteration = 0
        react_history = ""
        
        while iteration < max_iterations:
            iteration += 1
            logger.info(f"ReAct Loop - Iteration {iteration}")
            
            # Prepare message payload
            current_messages = list(messages)
            if react_history:
                current_messages[-1] = Message(
                    "user", 
                    f"{user_query}\n\n[Current Agent Execution State]:\n{react_history}"
                )
            
            # Call LLM
            try:
                response = self.llm_service.chat(current_messages, config)
                response_text = response.get("content", "").strip()
            except Exception as e:
                logger.error(f"Error calling LLM Service: {e}")
                yield AgentStep("final_answer", f"Error communicating with LLM: {str(e)}")
                return
            
            react_history += f"\n{response_text}"
            
            # Parse thought
            thought_match = re.search(r"Thought:\s*(.*?)(?=Action:|Final Answer:|$)", response_text, re.DOTALL | re.IGNORECASE)
            thought_content = thought_match.group(1).strip() if thought_match else response_text
            
            yield AgentStep("thought", thought_content, {"iteration": iteration})
            
            # Parse final answer
            final_match = re.search(r"Final Answer:\s*(.*)", response_text, re.DOTALL | re.IGNORECASE)
            if final_match:
                yield AgentStep("final_answer", final_match.group(1).strip())
                break
                
            # Parse action
            action_match = re.search(r"Action:\s*([a-zA-Z0-9_-]+):(.*)", response_text, re.IGNORECASE)
            if action_match:
                tool_name = action_match.group(1).strip()
                tool_arg = action_match.group(2).strip()
                
                yield AgentStep("action", f"Tool: {tool_name} | Argument: {tool_arg}", {"tool": tool_name, "argument": tool_arg})
                
                # Run tool
                if tool_name in self.tools:
                    try:
                        observation = self.tools[tool_name].execute(tool_arg)
                    except Exception as e:
                        observation = f"Error executing tool '{tool_name}': {str(e)}"
                else:
                    observation = f"Error: Tool '{tool_name}' is not registered."
                    
                yield AgentStep("observation", observation)
                react_history += f"\nObservation: {observation}"
            else:
                if not final_match:
                    yield AgentStep("final_answer", response_text)
                    break
        else:
            yield AgentStep("final_answer", "Reached maximum execution steps without finding a final answer.")
