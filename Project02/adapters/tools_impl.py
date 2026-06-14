import os
import re
import sympy
from domain.interfaces import ITool

# Sandbox root path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

class CalculateTool(ITool):
    """
    Adapter Tool: Evaluates safe mathematical expressions via SymPy.
    """
    @property
    def name(self) -> str:
        return "calculate"

    @property
    def description(self) -> str:
        return "calculate(expression): Evaluates mathematical expression. E.g., calculate('2 + 3 * 4')"

    def execute(self, argument: str) -> str:
        try:
            clean_expr = re.sub(r'[^0-9+\-*/().\s]', '', argument)
            if not clean_expr.strip():
                return "Error: Empty or invalid expression."
            result = sympy.sympify(clean_expr)
            return str(result)
        except Exception as e:
            return f"Error evaluating expression: {str(e)}"


class ListDirectoryTool(ITool):
    """
    Adapter Tool: Lists contents in the sandbox directory.
    """
    @property
    def name(self) -> str:
        return "list_directory"

    @property
    def description(self) -> str:
        return "list_directory(path): Lists directory files. Default path is '.'. E.g., list_directory('.') or list_directory('subfolder')"

    def execute(self, argument: str) -> str:
        try:
            path = argument.strip().strip("'\"") or "."
            target_path = os.path.abspath(os.path.join(BASE_DIR, path))
            
            # Sandbox verification
            if not target_path.startswith(BASE_DIR):
                return "Error: Access denied (path outside sandbox directory)."
                
            if not os.path.exists(target_path):
                return f"Error: Path '{path}' does not exist."
                
            items = os.listdir(target_path)
            if not items:
                return f"Directory '{path}' is empty."
                
            result = []
            for item in items:
                full_item_path = os.path.join(target_path, item)
                is_dir = os.path.isdir(full_item_path)
                prefix = "[DIR] " if is_dir else "[FILE]"
                size = f" ({os.path.getsize(full_item_path)} bytes)" if not is_dir else ""
                result.append(f"{prefix} {item}{size}")
                
            return "\n".join(result)
        except Exception as e:
            return f"Error listing directory: {str(e)}"


class ReadFileTool(ITool):
    """
    Adapter Tool: Reads local sandbox text file.
    """
    @property
    def name(self) -> str:
        return "read_local_file"

    @property
    def description(self) -> str:
        return "read_local_file(filename): Reads text contents of a file. E.g., read_local_file('notes.txt')"

    def execute(self, argument: str) -> str:
        try:
            filename = argument.strip().strip("'\"")
            safe_name = os.path.basename(filename)
            file_path = os.path.join(BASE_DIR, safe_name)
            
            if not os.path.exists(file_path):
                return f"Error: File '{filename}' not found."
                
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except Exception as e:
            return f"Error reading file: {str(e)}"


class WriteFileTool(ITool):
    """
    Adapter Tool: Writes to local sandbox file.
    """
    @property
    def name(self) -> str:
        return "write_local_file"

    @property
    def description(self) -> str:
        return "write_local_file(filename, content): Writes string content to a local file. E.g., write_local_file('output.txt', 'hello world')"

    def execute(self, argument: str) -> str:
        try:
            # We parse 'filename, content' or 'filename' and write content
            # Let's support both comma separated input and plain filename
            # Since LLM might pass arguments differently, we try to split by the first comma
            # if we have commas, otherwise we write the argument.
            parts = argument.split(",", 1)
            filename = parts[0].strip().strip("'\"")
            content = parts[1].strip() if len(parts) > 1 else ""
            
            # Clean outer quotes if any
            if content.startswith("'") and content.endswith("'"):
                content = content[1:-1]
            elif content.startswith('"') and content.endswith('"'):
                content = content[1:-1]
                
            # Replace escaped newlines
            content = content.replace('\\n', '\n')
            
            safe_name = os.path.basename(filename)
            file_path = os.path.join(BASE_DIR, safe_name)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
                
            return f"Successfully wrote {len(content)} characters to '{safe_name}'."
        except Exception as e:
            return f"Error writing file: {str(e)}"
