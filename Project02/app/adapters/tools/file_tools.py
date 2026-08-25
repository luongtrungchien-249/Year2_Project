import os
from typing import Type
from pydantic import BaseModel, Field
from app.domain.interfaces import ITool
from app.core.security import SandboxSecurity, SecurityError

class ListDirectorySchema(BaseModel):
    path: str = Field(
        default=".",
        description="Relative path inside sandbox directory. Default is '.' for root sandbox."
    )

class ListDirectoryTool(ITool):
    """
    Sandboxed directory listing tool.
    """
    @property
    def name(self) -> str:
        return "list_directory"

    @property
    def description(self) -> str:
        return "Lists files and folders inside the secure isolated sandbox directory."

    @property
    def args_schema(self) -> Type[BaseModel]:
        return ListDirectorySchema

    async def execute(self, path: str = ".", **kwargs) -> str:
        try:
            target_path = SandboxSecurity.resolve_safe_path(path)
            if not target_path.exists():
                return f"Error: Path '{path}' does not exist inside sandbox."
            if not target_path.is_dir():
                return f"Error: Path '{path}' is not a directory."

            items = os.listdir(target_path)
            if not items:
                return f"Sandbox directory '{path}' is currently empty."

            output = []
            for item in sorted(items):
                item_full = target_path / item
                if item_full.is_dir():
                    output.append(f"[DIR]  {item}/")
                else:
                    size = item_full.stat().st_size
                    output.append(f"[FILE] {item} ({size} bytes)")

            return "\n".join(output)
        except SecurityError as sec_err:
            return f"Security Violation: {str(sec_err)}"
        except Exception as e:
            return f"Error listing directory: {str(e)}"


class ReadFileSchema(BaseModel):
    filename: str = Field(
        ...,
        description="Relative filename inside the isolated sandbox to read, e.g. 'report.txt' or 'data/output.json'"
    )

class ReadFileTool(ITool):
    """
    Sandboxed file reading tool.
    """
    @property
    def name(self) -> str:
        return "read_file"

    @property
    def description(self) -> str:
        return "Reads text content from a file inside the isolated sandbox."

    @property
    def args_schema(self) -> Type[BaseModel]:
        return ReadFileSchema

    async def execute(self, filename: str, **kwargs) -> str:
        try:
            target_file = SandboxSecurity.resolve_safe_path(filename)
            SandboxSecurity.validate_file_extension(target_file)

            if not target_file.exists():
                return f"Error: File '{filename}' not found in sandbox."
            if not target_file.is_file():
                return f"Error: '{filename}' is a directory, not a file."

            with open(target_file, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()

            return content
        except SecurityError as sec_err:
            return f"Security Violation: {str(sec_err)}"
        except Exception as e:
            return f"Error reading file '{filename}': {str(e)}"


class WriteFileSchema(BaseModel):
    filename: str = Field(
        ...,
        description="Relative filename to write inside sandbox, e.g. 'summary.txt'"
    )
    content: str = Field(
        ...,
        description="The full text content to write into the file"
    )

class WriteFileTool(ITool):
    """
    Sandboxed file writing tool.
    """
    @property
    def name(self) -> str:
        return "write_file"

    @property
    def description(self) -> str:
        return "Writes or updates text content into a file strictly inside the isolated sandbox."

    @property
    def args_schema(self) -> Type[BaseModel]:
        return WriteFileSchema

    async def execute(self, filename: str, content: str, **kwargs) -> str:
        try:
            target_file = SandboxSecurity.resolve_safe_path(filename)
            SandboxSecurity.validate_file_extension(target_file)
            
            content_bytes = content.encode("utf-8")
            SandboxSecurity.validate_file_size(len(content_bytes))

            # Ensure parent directories exist within sandbox
            target_file.parent.mkdir(parents=True, exist_ok=True)

            with open(target_file, "w", encoding="utf-8") as f:
                f.write(content)

            return f"Successfully written {len(content)} characters to sandbox file '{target_file.name}'."
        except SecurityError as sec_err:
            return f"Security Violation: {str(sec_err)}"
        except Exception as e:
            return f"Error writing file '{filename}': {str(e)}"
