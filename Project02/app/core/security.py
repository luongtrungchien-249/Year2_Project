import os
from pathlib import Path
from app.core.config import settings

class SecurityError(Exception):
    """Raised when a security boundary is violated."""
    pass

class SandboxSecurity:
    """
    Core Security Utility: Enforces isolated sandbox constraints,
    path traversal prevention, and file size quotas.
    """
    @classmethod
    def get_sandbox_path(cls) -> Path:
        sandbox_dir = Path(settings.SANDBOX_ROOT_DIR).resolve()
        sandbox_dir.mkdir(parents=True, exist_ok=True)
        return sandbox_dir

    @classmethod
    def resolve_safe_path(cls, relative_path: str) -> Path:
        """
        Resolves relative path within the sandbox root directory.
        Raises SecurityError if the resolved path escapes the sandbox.
        """
        if not relative_path or relative_path.strip() in ("", ".", "/"):
            return cls.get_sandbox_path()

        # Clean string
        clean_name = relative_path.strip().strip("'\"")
        
        # Resolve target path against sandbox root
        sandbox_dir = cls.get_sandbox_path()
        target_path = (sandbox_dir / clean_name).resolve()

        # Path Traversal Check (must be child of sandbox directory)
        try:
            target_path.relative_to(sandbox_dir)
        except ValueError:
            raise SecurityError(
                f"Access Denied: Path '{relative_path}' violates sandbox boundary (Path Traversal Detected)."
            )

        return target_path

    @classmethod
    def validate_file_extension(cls, file_path: Path) -> None:
        """
        Verifies that file extension is among allowed whitelist.
        """
        if file_path.suffix and file_path.suffix.lower() not in settings.ALLOWED_EXTENSIONS:
            allowed = ", ".join(settings.ALLOWED_EXTENSIONS)
            raise SecurityError(
                f"Access Denied: Extension '{file_path.suffix}' is not permitted. Allowed: {allowed}"
            )

    @classmethod
    def validate_file_size(cls, content_length: int) -> None:
        """
        Verifies file content size against quota.
        """
        if content_length > settings.MAX_FILE_SIZE_BYTES:
            raise SecurityError(
                f"Quota Exceeded: File size ({content_length} bytes) exceeds max limit ({settings.MAX_FILE_SIZE_BYTES} bytes)."
            )
