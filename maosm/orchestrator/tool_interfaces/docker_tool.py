import shlex
import subprocess
from typing import Any, Dict, List, Optional


class DockerTool:
    """
    A tool for performing Docker operations.
    Wraps the docker CLI.
    """

    def execute(self, command: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a docker command.
        
        Supported commands:
        - build: tag, path (default "."), dockerfile (optional)
        - run: image, command (optional), ports (dict), volumes (dict), detach (bool), name (optional)
        - stop: container_id
        - list: all (bool)
        - logs: container_id, tail (int)
        - rm: container_id, force (bool)
        """
        cmd_type = command

        try:
            if cmd_type == "build":
                return self._build(args.get("tag"), args.get("path", "."), args.get("dockerfile"))
            elif cmd_type == "run":
                return self._run(
                    args.get("image"),
                    args.get("command"),
                    args.get("ports", {}),
                    args.get("volumes", {}),
                    args.get("detach", True),
                    args.get("name")
                )
            elif cmd_type == "stop":
                return self._stop(args.get("container_id"))
            elif cmd_type == "list":
                return self._list(args.get("all", False))
            elif cmd_type == "logs":
                return self._logs(args.get("container_id"), args.get("tail", 100))
            elif cmd_type == "rm":
                return self._rm(args.get("container_id"), args.get("force", False))
            else:
                return {"error": f"Unknown docker command: {cmd_type}"}
        except Exception as e:
            return {"error": str(e)}

    def _run_docker(self, args: List[str]) -> Dict[str, Any]:
        try:
            full_cmd = ["docker"] + args

            result = subprocess.run(
                full_cmd,
                capture_output=True,
                text=True,
                check=False
            )

            if result.returncode == 0:
                return {"status": "success", "output": result.stdout.strip()}
            else:
                return {"status": "error", "error": result.stderr.strip(), "output": result.stdout.strip()}
        except FileNotFoundError:
            return {"status": "error", "error": "docker command not found. Is docker installed?"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _build(self, tag: str, path: str, dockerfile: Optional[str]) -> Dict[str, Any]:
        if not tag:
            return {"error": "tag is required for build"}

        args = ["build", "-t", tag]
        if dockerfile:
            args.extend(["-f", dockerfile])
        args.append(path)

        return self._run_docker(args)

    def _run(self, image: str, command: Optional[str], ports: Dict[str, str],
             volumes: Dict[str, str], detach: bool, name: Optional[str]) -> Dict[str, Any]:
        if not image:
            return {"error": "image is required for run"}

        args = ["run"]

        if detach:
            args.append("-d")

        if name:
            args.extend(["--name", name])

        for host_port, container_port in ports.items():
            args.extend(["-p", f"{host_port}:{container_port}"])

        for host_path, container_path in volumes.items():
            args.extend(["-v", f"{host_path}:{container_path}"])

        args.append(image)

        if command:
            # Split command string into args if it's a string
            if isinstance(command, str):
                args.extend(shlex.split(command))
            else:
                args.extend(command)

        return self._run_docker(args)

    def _stop(self, container_id: str) -> Dict[str, Any]:
        if not container_id:
            return {"error": "container_id is required for stop"}
        return self._run_docker(["stop", container_id])

    def _list(self, show_all: bool) -> Dict[str, Any]:
        args = ["ps"]
        if show_all:
            args.append("-a")
        return self._run_docker(args)

    def _logs(self, container_id: str, tail: int) -> Dict[str, Any]:
        if not container_id:
            return {"error": "container_id is required for logs"}
        return self._run_docker(["logs", "--tail", str(tail), container_id])

    def _rm(self, container_id: str, force: bool) -> Dict[str, Any]:
        if not container_id:
            return {"error": "container_id is required for rm"}
        args = ["rm"]
        if force:
            args.append("-f")
        args.append(container_id)
        return self._run_docker(args)
