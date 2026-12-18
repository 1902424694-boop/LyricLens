"""Run the Windows launcher in cmd.exe without requiring a Docker daemon."""

import os
import subprocess
from pathlib import Path

import pytest


@pytest.mark.skipif(os.name != "nt", reason="Requires Windows cmd.exe")
@pytest.mark.parametrize(
    "engine, expected",
    [(b"linux\n", 0), (b"linux\r\n", 0), (b"windows\n", 1), (b"", 1)],
    ids=["linux-lf", "linux-crlf", "windows", "unavailable"],
)
def test_engine_detection(tmp_path, engine, expected):
    source = Path(__file__).resolve().parents[1] / "start-docker.cmd"
    # Use TYPE to replay Docker's exact output, including LF-only line endings.
    (tmp_path / "engine.txt").write_bytes(engine)
    (tmp_path / "stub.cmd").write_text(
        "@echo off\n"
        'if "%1"=="info" type engine.txt\n'
        'if "%1 %2"=="compose up" echo started>started.txt\n'
        'if "%1 %2"=="compose port" echo 127.0.0.1:8080\n'
        "exit /b 0\n",
        encoding="ascii",
    )
    script = source.read_text(encoding="ascii").replace("docker.exe", "call stub.cmd")
    (tmp_path / source.name).write_text(script, encoding="ascii")
    result = subprocess.run(
        ["cmd.exe", "/d", "/c", source.name],
        cwd=tmp_path,
        env={**os.environ, "PATH": str(Path(os.environ["SystemRoot"]) / "System32")},
        input=b"\r\n",
        capture_output=True,
        timeout=15,
    )
    assert result.returncode == expected, (result.stdout, result.stderr)
    assert (tmp_path / "started.txt").exists() == (expected == 0)
    if expected == 0:
        assert b"http://127.0.0.1:8080/" in result.stdout
    else:
        assert b"Linux engine" in result.stdout
