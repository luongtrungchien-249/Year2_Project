import sys
import os
import json
import logging
from flask import Flask, render_template, request, Response, jsonify

# Add sandbox root path to sys.path to allow correct imports of domain, usecases, and adapters
root_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if root_path not in sys.path:
    sys.path.append(root_path)

from domain.entities import Message, AgentConfig
from adapters.config_repo import JSONConfigRepository
from adapters.llm_service import LLMServiceAdapter
from adapters.tools_impl import CalculateTool, ListDirectoryTool, ReadFileTool, WriteFileTool
from usecases.run_agent import RunAgentUseCase
from usecases.run_chat import RunChatUseCase
from usecases.manage_config import ManageConfigUseCase

# Enable Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("CleanArchitectureServer")

# Initialize Flask with explicit templates/static folders relative to this script
app = Flask(__name__, template_folder='templates', static_folder='static')

# Composition Root - Initializing Dependencies
CONFIG_FILE_PATH = os.path.join(root_path, "agent_config.json")
config_repo = JSONConfigRepository(CONFIG_FILE_PATH)
llm_service = LLMServiceAdapter()

# Registering Tools
tools = [
    CalculateTool(),
    ListDirectoryTool(),
    ReadFileTool(),
    WriteFileTool()
]

# Initializing Use Cases
run_agent_usecase = RunAgentUseCase(llm_service, tools)
run_chat_usecase = RunChatUseCase(llm_service)
manage_config_usecase = ManageConfigUseCase(config_repo)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/config', methods=['GET', 'POST'])
def api_config():
    if request.method == 'GET':
        config = manage_config_usecase.get_config()
        return jsonify(config.to_dict())
    
    elif request.method == 'POST':
        data = request.json or {}
        config = AgentConfig(
            api_key=data.get("api_key", ""),
            base_url=data.get("base_url", ""),
            model=data.get("model", ""),
            temperature=float(data.get("temperature", 0.7)),
            max_tokens=int(data.get("max_tokens", 1500))
        )
        manage_config_usecase.update_config(config)
        return jsonify({"status": "success", "config": config.to_dict()})


@app.route('/api/agent/run', methods=['POST'])
def api_agent_run():
    data = request.json or {}
    user_query = data.get("message", "")
    history_data = data.get("history", [])

    if not user_query:
        return jsonify({"error": "Message parameter is required"}), 400

    # Retrieve current configuration
    config = manage_config_usecase.get_config()

    # Map message history to Domain Entities
    history = [Message.from_dict(m) for m in history_data]

    def generate_events():
        try:
            # Execute Use Case and stream steps
            for step in run_agent_usecase.execute(user_query, config, history):
                yield f"data: {json.dumps(step.to_dict())}\n\n"
        except Exception as e:
            logger.error(f"Error executing agent run: {e}")
            error_step = {
                "type": "final_answer",
                "content": f"System Error: {str(e)}"
            }
            yield f"data: {json.dumps(error_step)}\n\n"

    return Response(generate_events(), mimetype='text/event-stream')


@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.json or {}
    user_query = data.get("message", "")
    history_data = data.get("history", [])

    if not user_query:
        return jsonify({"error": "Message is required"}), 400

    config = manage_config_usecase.get_config()
    history = [Message.from_dict(m) for m in history_data]

    try:
        response = run_chat_usecase.execute(user_query, config, history)
        return jsonify(response)
    except Exception as e:
        logger.error(f"Error executing direct chat: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    # Run server locally on localhost:5000
    app.run(host='127.0.0.1', port=5000, debug=True)
