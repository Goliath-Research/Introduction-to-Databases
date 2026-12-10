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


@pytest.mark.parametrize(("folder", "content_file", "notebook_file"), MODULES)
def test_no_todo_markers_in_published_course(
    folder: str, content_file: str, notebook_file: str
) -> None:
    for filename in (content_file, notebook_file):
        text = (REPO_ROOT / folder / filename).read_text(encoding="utf-8")
        assert "TODO" not in text, f"Found unfinished TODO marker in {folder}/{filename}"


def test_module_2_sql_graders_accept_reference_solutions() -> None:
    notebook_path = REPO_ROOT / "2 - Relational Databases" / "02_relational_databases.py"
    spec = importlib.util.spec_from_file_location(notebook_path.stem, notebook_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    _, defs = module.app.run()
    ref_solutions = defs["REFERENCE_SOLUTIONS"]
    check_sql = defs["check_sql_exercise"]

    assert set(ref_solutions) == {
        "lesson_1",
        "lesson_1_distinct",
        "lesson_2",
        "lesson_2_null_like",
        "lesson_2_precedence",
        "lesson_3",
        "lesson_3_where_having",
        "lesson_4_inner",
        "lesson_4",
    }
    for exercise_id, sql in ref_solutions.items():
        passed, msg = check_sql(exercise_id, sql)
        assert passed, f"Reference solution failed for {exercise_id}: {msg}"

        wrong_passed, _ = check_sql(exercise_id, "SELECT 1 AS wrong;")
        assert not wrong_passed, f"Grader unexpectedly accepted wrong query for {exercise_id}"

        starter_passed, _ = check_sql(exercise_id, defs["STARTERS"][exercise_id])
        assert not starter_passed, f"Starter query should not already pass {exercise_id}"


def test_module_2_hidden_dataset_rejects_hard_coded_answers() -> None:
    notebook_path = REPO_ROOT / "2 - Relational Databases" / "02_relational_databases.py"
    spec = importlib.util.spec_from_file_location(notebook_path.stem, notebook_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    _, defs = module.app.run()
    ref_solutions = defs["REFERENCE_SOLUTIONS"]
    check_sql = defs["check_sql_exercise"]
    run_sql = defs["run_readonly_sql"]

    for exercise_id, sql in ref_solutions.items():
        cols, sample_rows, _ = run_sql(sql, "sample")
        _, hidden_rows, _ = run_sql(sql, "hidden")
        assert sample_rows and hidden_rows, f"{exercise_id} must return rows on both datasets"
        assert sample_rows != hidden_rows, f"Hidden dataset must change the answer for {exercise_id}"

        # Build a query that returns the sample answer as literal values; it must not pass.
        def _literal(value: object) -> str:
            if value is None:
                return "NULL"
            if isinstance(value, str):
                return "'" + value.replace("'", "''") + "'"
            return repr(value)

        selects = [
            "SELECT " + ", ".join(f"{_literal(row[c])} AS {c}" for c in cols) for row in sample_rows
        ]
        hard_coded = " UNION ALL ".join(selects)
        passed, _ = check_sql(exercise_id, hard_coded)
        assert not passed, f"Hard-coded answer unexpectedly passed {exercise_id}"
