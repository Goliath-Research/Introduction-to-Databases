"""Verification suite for Goliath Research Academy: Introduction to Databases."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]

MODULES = [
    ("1 - Data Fundamentals", "01_content.md", "01_data_fundamentals.py"),
    ("2 - Relational Databases", "02_content.md", "02_relational_databases.py"),
    ("3 - NoSQL Families", "03_content.md", "03_nosql_families.py"),
    (
        "4 - Object-Oriented and Multi-Model Databases",
        "04_content.md",
        "04_object_oriented_and_multi_model.py",
    ),
    ("5 - Real-Time and Time-Series", "05_content.md", "05_real_time_and_time_series.py"),
    ("6 - Analytical Databases", "06_content.md", "06_analytical_databases.py"),
    ("7 - Vector Databases for AI", "07_content.md", "07_vector_databases_for_ai.py"),
    ("8 - Cloud and Serverless Databases", "08_content.md", "08_cloud_and_serverless.py"),
    (
        "9 - Security, Privacy and Governance",
        "09_content.md",
        "09_security_privacy_and_governance.py",
    ),
    ("10 - Capstone", "10_content.md", "10_capstone.py"),
]


@pytest.mark.parametrize(("folder", "content_file", "notebook_file"), MODULES)
def test_module_structure_exists(folder: str, content_file: str, notebook_file: str) -> None:
    module_dir = REPO_ROOT / folder
    assert module_dir.is_dir(), f"Missing module directory: {folder}"
    assert (module_dir / content_file).is_file(), f"Missing content guide: {folder}/{content_file}"
    assert (module_dir / notebook_file).is_file(), f"Missing notebook: {folder}/{notebook_file}"


@pytest.mark.parametrize(("folder", "content_file", "notebook_file"), MODULES)
def test_marimo_notebook_initializes_and_runs_headless(
    folder: str, content_file: str, notebook_file: str
) -> None:
    notebook_path = REPO_ROOT / folder / notebook_file
    spec = importlib.util.spec_from_file_location(notebook_path.stem, notebook_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert hasattr(module, "app"), f"{notebook_file} must define a marimo App named `app`"
    module.app._maybe_initialize()

    proc = subprocess.run(
        [sys.executable, str(notebook_path)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert proc.returncode == 0, (
        f"Headless execution failed for {notebook_file}:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )


@pytest.mark.parametrize(("folder", "content_file", "notebook_file"), MODULES)
def test_marimo_check_passes(folder: str, content_file: str, notebook_file: str) -> None:
    notebook_path = REPO_ROOT / folder / notebook_file
    proc = subprocess.run(
        [sys.executable, "-m", "marimo", "check", str(notebook_path)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert proc.returncode == 0, (
        f"`marimo check` failed for {notebook_file}:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
