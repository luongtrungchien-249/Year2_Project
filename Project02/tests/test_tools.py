import pytest
import shutil
from pathlib import Path
from app.adapters.tools.math_tool import CalculateTool
from app.adapters.tools.file_tools import ListDirectoryTool, ReadFileTool, WriteFileTool
from app.core.security import SandboxSecurity, SecurityError

@pytest.fixture(autouse=True)
def setup_sandbox():
    sandbox_dir = SandboxSecurity.get_sandbox_path()
    # Clean before test
    if sandbox_dir.exists():
        for item in sandbox_dir.iterdir():
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)
    yield
    # Clean after test
    if sandbox_dir.exists():
        for item in sandbox_dir.iterdir():
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)

@pytest.mark.asyncio
async def test_calculate_tool():
    tool = CalculateTool()
    res = await tool.execute(expression="25 * 4 + 10")
    assert "110" in res

@pytest.mark.asyncio
async def test_calculate_tool_complex():
    tool = CalculateTool()
    res = await tool.execute(expression="sqrt(144) * 2")
    assert "24" in res

@pytest.mark.asyncio
async def test_sandboxed_file_lifecycle():
    write_tool = WriteFileTool()
    read_tool = ReadFileTool()
    list_tool = ListDirectoryTool()

    # 1. Write file
    write_res = await write_tool.execute(filename="test_note.txt", content="Hello AI Production!")
    assert "Successfully written" in write_res

    # 2. List directory
    list_res = await list_tool.execute(path=".")
    assert "test_note.txt" in list_res

    # 3. Read file
    read_res = await read_tool.execute(filename="test_note.txt")
    assert read_res == "Hello AI Production!"

@pytest.mark.asyncio
async def test_security_path_traversal_prevention():
    read_tool = ReadFileTool()
    write_tool = WriteFileTool()

    # Attempt to read outside sandbox
    read_res = await read_tool.execute(filename="../../README.md")
    assert "Security Violation" in read_res or "Access Denied" in read_res

    # Attempt to write outside sandbox
    write_res = await write_tool.execute(filename="../dangerous.py", content="evil()")
    assert "Security Violation" in write_res or "Access Denied" in write_res
