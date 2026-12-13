# <AI-Generated START>
"""Code-execution scorer: run model-generated code against hidden tests.

The strongest, least-gameable coding signal. Defense-in-depth sandboxing:
  * isolated temporary working directory (removed after the run)
  * wall-clock timeout (killed on expiry)
  * POSIX resource limits (CPU seconds, file size, address space) via a preexec hook
  * a minimal environment and an isolated interpreter (python -I)
  * a preamble that disables socket creation, so generated code cannot use the network

NOTE: this stops accidental and casual-malicious code. It is NOT a substitute for
OS-level isolation. For untrusted models, run the whole harness inside a container or
firejail. See README > Security.
"""

from __future__ import annotations

import os
import re
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

from .base import ScoreResult, register

try:  # POSIX only; absent on Windows
    import resource
except ImportError:  # pragma: no cover - platform dependent
    resource = None  # type: ignore[assignment]

DEFAULT_TIMEOUT = 10
DEFAULT_FSIZE_BYTES = 10 * 1024 * 1024  # 10 MB of writes
DEFAULT_MEMORY_MB = 2048  # address-space cap (RLIMIT_AS); override per case with `memory_mb`

# Disables network access from within the sandboxed script by neutralising socket
# creation. Re-importing `socket` returns this same (mutated) module object.
_NETWORK_GUARD = (
    "import socket as _guard_sock\n"
    "def _blocked(*a, **k):\n"
    "    raise OSError('network disabled in sandbox')\n"
    "_guard_sock.socket = _blocked\n"
)

_FENCE = re.compile(r"```(?:python|py)?\s*(.*?)```", re.DOTALL)


def extract_code(output: str) -> str:
    """Return the code from a fenced block, or the raw output if there is no fence."""
    match = _FENCE.search(output)
    return match.group(1) if match else output


def _child_limits(cpu_seconds: int, memory_bytes: int):  # pragma: no cover - child process only
    # Values are passed in, not read from the environment: this runs after fork in the child,
    # where os.environ is the parent's, not the sandbox env.
    if resource is None:
        return
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds))
    resource.setrlimit(resource.RLIMIT_FSIZE, (DEFAULT_FSIZE_BYTES, DEFAULT_FSIZE_BYTES))
    resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))


@register("code_exec")
def code_exec(output: str, spec: dict, context: dict) -> ScoreResult:
    code = extract_code(output).strip()
    if not code:
        return ScoreResult(0.0, False, "no code found in output")

    timeout = int(spec.get("timeout", DEFAULT_TIMEOUT))
    memory_bytes = int(spec.get("memory_mb", DEFAULT_MEMORY_MB)) * 1024 * 1024
    # Exit 0 alone is not a pass: candidate code could sys.exit(0) before the tests run.
    sentinel = f"__EVAL_TESTS_DONE_{secrets.token_hex(8)}__"
    script = f"{_NETWORK_GUARD}\n{code}\n\n{spec.get('test_code', '')}\nprint({sentinel!r})\n"

    with tempfile.TemporaryDirectory(prefix="ollama-evals-") as workdir:
        script_path = Path(workdir) / "_candidate.py"
        script_path.write_text(script)
        env = {
            "PATH": os.environ.get("PATH", ""),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONIOENCODING": "utf-8",
        }
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(script_path)],
                cwd=workdir,
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout,
                preexec_fn=(
                    (lambda: _child_limits(timeout + 1, memory_bytes))
                    if resource is not None else None
                ),
            )
        except subprocess.TimeoutExpired:
            return ScoreResult(0.0, False, f"timeout after {timeout}s")

    if proc.returncode == 0 and sentinel in proc.stdout:
        return ScoreResult(1.0, True)
    if proc.returncode == 0:
        return ScoreResult(0.0, False, "tests did not complete: candidate exited before they ran")
    detail = (proc.stderr or proc.stdout or "").strip()
    return ScoreResult(0.0, False, _tail(detail))


def _tail(text: str, lines: int = 12) -> str:
    return "\n".join(text.splitlines()[-lines:])
# <AI-Generated END>
