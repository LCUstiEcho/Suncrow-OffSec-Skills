"""Shared helpers for tests that exercise the offline checkers under ``skills/*/scripts``.

This module is imported by the ``test_*.py`` files; it is not itself a test module.
The scripts are loaded by file path because skill directories are not Python packages.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
from pathlib import Path

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parent.parent


def load_checker(skill: str, script: str):
    path = REPO_ROOT / "skills" / skill / "scripts" / script
    module_name = f"checker_{skill.replace('-', '_')}_{script.replace('.', '_')}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load checker: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def run_checker(module, argv: list[str]) -> tuple[int, str, str]:
    """Run ``module.main(argv)`` and capture its exit code, stdout and stderr."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = module.main(argv)
        except SystemExit as exc:  # argparse errors
            code = exc.code if isinstance(exc.code, int) else 2
    return int(code), out.getvalue(), err.getvalue()
