import os
from typing import Any, Dict, Optional


class FileEditTool:
    """
    A tool for performing precise file edits.
    Useful for agents to modify code without rewriting entire files.
    """

    def execute(self, command: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a file edit command.
        
        Supported commands:
        - replace_string: file_path, old_string, new_string
        - insert_line: file_path, line_number (1-indexed), content
        - append_file: file_path, content
        - read_file: file_path, start_line (optional), end_line (optional)
        """
        cmd_type = command

        try:
            if cmd_type == "replace_string":
                return self._replace_string(args.get("file_path"), args.get("old_string"), args.get("new_string"))
            elif cmd_type == "insert_line":
                return self._insert_line(args.get("file_path"), args.get("line_number"), args.get("content"))
            elif cmd_type == "append_file":
                return self._append_file(args.get("file_path"), args.get("content"))
            elif cmd_type == "read_file":
                return self._read_file(args.get("file_path"), args.get("start_line"), args.get("end_line"))
            else:
                return {"error": f"Unknown file edit command: {cmd_type}"}
        except Exception as e:
            return {"error": str(e)}

    def _replace_string(self, file_path: str, old_string: str, new_string: str) -> Dict[str, Any]:
        if not file_path or not old_string or new_string is None:
            return {"error": "file_path, old_string, and new_string are required"}

        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}"}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            if old_string not in content:
                return {"error": "old_string not found in file"}

            new_content = content.replace(old_string, new_string)

            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)

            return {"status": "success", "message": f"Replaced occurrence(s) of string in {file_path}"}
        except Exception as e:
            return {"error": str(e)}

    def _insert_line(self, file_path: str, line_number: int, content: str) -> Dict[str, Any]:
        if not file_path or line_number is None or content is None:
            return {"error": "file_path, line_number, and content are required"}

        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}"}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            if line_number < 1 or line_number > len(lines) + 1:
                return {"error": f"Line number {line_number} out of bounds (1-{len(lines)+1})"}

            # Insert (convert 1-indexed to 0-indexed)
            lines.insert(line_number - 1, content + "\n")

            with open(file_path, 'w', encoding='utf-8') as f:
                f.writelines(lines)

            return {"status": "success", "message": f"Inserted line at {line_number} in {file_path}"}
        except Exception as e:
            return {"error": str(e)}

    def _append_file(self, file_path: str, content: str) -> Dict[str, Any]:
        if not file_path or content is None:
            return {"error": "file_path and content are required"}

        try:
            with open(file_path, 'a', encoding='utf-8') as f:
                f.write(content)
                if not content.endswith("\n"):
                    f.write("\n")

            return {"status": "success", "message": f"Appended content to {file_path}"}
        except Exception as e:
            return {"error": str(e)}

    def _read_file(self, file_path: str, start_line: Optional[int] = None, end_line: Optional[int] = None) -> Dict[str, Any]:
        if not file_path:
            return {"error": "file_path is required"}

        if not os.path.exists(file_path):
            return {"error": f"File not found: {file_path}"}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            total_lines = len(lines)
            start = (start_line - 1) if start_line else 0
            end = end_line if end_line else total_lines

            # Clamp
            start = max(0, start)
            end = min(total_lines, end)

            content = "".join(lines[start:end])

            return {
                "status": "success",
                "content": content,
                "total_lines": total_lines,
                "lines_read": f"{start+1}-{end}"
            }
        except Exception as e:
            return {"error": str(e)}
