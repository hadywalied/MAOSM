import subprocess
from typing import Any, Dict, List, Optional


class GitTool:
    """
    A tool for performing Git operations.
    Wraps the git CLI.
    """

    def execute(self, command: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a git command.
        
        Supported commands:
        - clone: repo_url, dest_path
        - checkout: branch_name, create (bool), cwd
        - commit: message, files (list), cwd
        - push: remote, branch, cwd
        - pull: remote, branch, cwd
        - status: cwd
        - log: limit (int), cwd
        - init: cwd
        """
        cmd_type = command

        try:
            if cmd_type == "clone":
                return self._clone(args.get("repo_url"), args.get("dest_path"))
            elif cmd_type == "checkout":
                return self._checkout(args.get("branch_name"), args.get("create", False), args.get("cwd"))
            elif cmd_type == "commit":
                return self._commit(args.get("message"), args.get("files", ["."]), args.get("cwd"))
            elif cmd_type == "push":
                return self._push(args.get("remote", "origin"), args.get("branch", "main"), args.get("cwd"))
            elif cmd_type == "pull":
                return self._pull(args.get("remote", "origin"), args.get("branch", "main"), args.get("cwd"))
            elif cmd_type == "status":
                return self._status(args.get("cwd"))
            elif cmd_type == "log":
                return self._log(args.get("limit", 5), args.get("cwd"))
            elif cmd_type == "init":
                return self._init(args.get("cwd"))
            else:
                return {"error": f"Unknown git command: {cmd_type}"}
        except Exception as e:
            return {"error": str(e)}

    def _run_git(self, args: List[str], cwd: Optional[str] = None) -> Dict[str, Any]:
        try:
            # Ensure we are running git
            full_cmd = ["git"] + args

            result = subprocess.run(
                full_cmd,
                cwd=cwd,
                capture_output=True,
                text=True,
                check=False # Don't raise exception on non-zero exit, return error in dict
            )

            if result.returncode == 0:
                return {"status": "success", "output": result.stdout.strip()}
            else:
                return {"status": "error", "error": result.stderr.strip(), "output": result.stdout.strip()}
        except FileNotFoundError:
            return {"status": "error", "error": "git command not found. Is git installed?"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _clone(self, repo_url: str, dest_path: str) -> Dict[str, Any]:
        if not repo_url or not dest_path:
            return {"error": "repo_url and dest_path are required for clone"}
        return self._run_git(["clone", repo_url, dest_path])

    def _checkout(self, branch_name: str, create: bool, cwd: str) -> Dict[str, Any]:
        if not branch_name:
            return {"error": "branch_name is required for checkout"}

        args = ["checkout"]
        if create:
            args.append("-b")
        args.append(branch_name)

        return self._run_git(args, cwd=cwd)

    def _commit(self, message: str, files: List[str], cwd: str) -> Dict[str, Any]:
        if not message:
            return {"error": "message is required for commit"}

        # First add files
        add_res = self._run_git(["add"] + files, cwd=cwd)
        if add_res.get("status") == "error":
            return add_res

        # Then commit
        return self._run_git(["commit", "-m", message], cwd=cwd)

    def _push(self, remote: str, branch: str, cwd: str) -> Dict[str, Any]:
        return self._run_git(["push", remote, branch], cwd=cwd)

    def _pull(self, remote: str, branch: str, cwd: str) -> Dict[str, Any]:
        return self._run_git(["pull", remote, branch], cwd=cwd)

    def _status(self, cwd: str) -> Dict[str, Any]:
        return self._run_git(["status"], cwd=cwd)

    def _log(self, limit: int, cwd: str) -> Dict[str, Any]:
        return self._run_git(["log", f"-n {limit}", "--oneline"], cwd=cwd)

    def _init(self, cwd: str) -> Dict[str, Any]:
        return self._run_git(["init"], cwd=cwd)
