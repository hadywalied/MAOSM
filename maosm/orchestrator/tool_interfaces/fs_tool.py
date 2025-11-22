import os
from pathlib import Path


class FileSystemTool:
    """
    Tool for interacting with the local file system.
    """
    def __init__(self, root_dir: str = "."):
        self.root_dir = Path(root_dir).resolve()

    def _validate_path(self, path: str) -> Path:
        """
        Validates that the path is within the root directory.
        """
        full_path = (self.root_dir / path).resolve()
        if not str(full_path).startswith(str(self.root_dir)):
            raise ValueError(f"Access denied: Path {path} is outside the root directory.")
        return full_path

    def read_file(self, path: str) -> str:
        """
        Reads the content of a file.
        """
        full_path = self._validate_path(path)
        if not full_path.exists():
            return f"Error: File {path} does not exist."
        if not full_path.is_file():
            return f"Error: {path} is not a file."

        try:
            with open(full_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            return f"Error reading file {path}: {e}"

    def write_file(self, path: str, content: str) -> str:
        """
        Writes content to a file. Overwrites if exists.
        """
        full_path = self._validate_path(path)
        try:
            full_path.parent.mkdir(parents=True, exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
            return f"Successfully wrote to {path}"
        except Exception as e:
            return f"Error writing to file {path}: {e}"

    def list_dir(self, path: str = ".") -> str:
        """
        Lists contents of a directory.
        """
        full_path = self._validate_path(path)
        if not full_path.exists():
            return f"Error: Directory {path} does not exist."
        if not full_path.is_dir():
            return f"Error: {path} is not a directory."

        try:
            items = os.listdir(full_path)
            return "\n".join(items)
        except Exception as e:
            return f"Error listing directory {path}: {e}"
