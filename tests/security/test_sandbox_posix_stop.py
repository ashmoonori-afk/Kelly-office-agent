"""A stop() that loses its process group race must not replace the AppError."""

import signal
import sys

import pytest

from kelly import sandbox
from kelly.contracts import AppError

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="POSIX process groups")


def test_timeout_still_reports_parser_timeout_when_killpg_is_denied(monkeypatch):
    monkeypatch.setattr(
        sandbox.os, "killpg",
        lambda pid, sig: (_ for _ in ()).throw(PermissionError("Operation not permitted")))
    code = "import sys,signal;sys.stdin.read();signal.pause()"
    with pytest.raises(AppError) as error:
        sandbox._run_worker([sys.executable, "-c", code], {}, timeout_s=0.5, memory_mb=128)
    assert error.value.code == "PARSER_TIMEOUT"
