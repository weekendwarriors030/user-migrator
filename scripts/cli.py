"""Run Azure DevOps and GitHub CLI commands with pipeline diagnostics."""

import json
import re
import shlex
import subprocess


class CommandError(RuntimeError):
    """A CLI command failed, optionally with an HTTP status from its output."""

    def __init__(self, command, returncode, stderr):
        self.returncode = returncode
        self.stderr = stderr or ""
        match = re.search(r"\bHTTP\s+(\d{3})\b", self.stderr)
        self.http_status = int(match.group(1)) if match else None
        super().__init__(
            f"Command failed with exit code {returncode}: {command}"
        )


def run_json(command, request_body=None):
    """Log a CLI call and all output, then return its JSON response."""
    printable_command = shlex.join(command)
    print(f"$ {printable_command}", flush=True)
    if request_body is not None:
        print("Request body:", flush=True)
        print(json.dumps(request_body, indent=2), flush=True)

    try:
        result = subprocess.run(
            command,
            input=json.dumps(request_body) if request_body is not None else None,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as error:
        print(f"Could not start command: {error}", flush=True)
        raise RuntimeError(f"Could not start: {printable_command}") from error

    # print(f"Exit code: {result.returncode}", flush=True)
    # if result.stdout:
    #     print("stdout:", flush=True)
    #     print(result.stdout.rstrip(), flush=True)
    if result.stderr:
        print("stderr:", flush=True)
        print(result.stderr.rstrip(), flush=True)

    if result.returncode:
        raise CommandError(printable_command, result.returncode, result.stderr)
    if not result.stdout.strip():
        return None

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Command returned invalid JSON: {printable_command}") from error
