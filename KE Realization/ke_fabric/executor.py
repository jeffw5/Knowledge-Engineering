"""Optional real test execution before the Tester's verdict.

The Tester persona reasons about code; it cannot run it. When enabled, the runtime writes the
Builder's artifacts to a scratch directory, runs pytest, and attaches the real output to
feedback_logs so the verdict rests on evidence. This executes model-written code on your
machine, so it is opt-in (--execute-tests).
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .workspace import write_artifacts


@dataclass
class ExecutionResult:
    ran: bool
    passed: bool
    returncode: int | None
    output: str


def run_python_tests(artifacts: list[dict], timeout_s: int = 300, max_output: int = 6000) -> ExecutionResult:
    has_tests = any(
        a["file_path"].endswith(".py") and Path(a["file_path"]).name.startswith("test")
        for a in artifacts
    )
    if not has_tests:
        return ExecutionResult(False, False, None, "no Python test files among artifacts; nothing executed")
    with tempfile.TemporaryDirectory(prefix="ke_fabric_exec_") as tmp:
        write_artifacts(artifacts, Path(tmp))
        try:
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"],
                cwd=tmp,
                capture_output=True,
                text=True,
                timeout=timeout_s,
            )
        except subprocess.TimeoutExpired:
            return ExecutionResult(True, False, None, f"pytest timed out after {timeout_s}s")
        out = (proc.stdout + proc.stderr).strip()
        if len(out) > max_output:
            out = "...[truncated]...\n" + out[-max_output:]
        return ExecutionResult(True, proc.returncode == 0, proc.returncode, out)
