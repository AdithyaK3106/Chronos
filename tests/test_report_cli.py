"""Tests for the static HTML report command."""

import sys

import pytest

from chronos.cli.main import main
from chronos.cli.report import render_report_html


def test_render_escapes_untrusted_paths(temp_repo):
    tmp_path, con, _ = temp_repo
    con.execute(
        "INSERT INTO code_nodes (id, name, path, kind) VALUES (?, ?, ?, ?)",
        ("evil", "evil", "<script>alert(1)</script>.py", "function"),
    )

    page = render_report_html(tmp_path, con)

    assert "&lt;script&gt;" in page
    assert "<script" not in page


def test_render_includes_repository_and_indexed_paths(temp_repo):
    tmp_path, con, _ = temp_repo
    indexed = "/work/example/chronos/cli/main.py"
    con.execute(
        "INSERT INTO code_nodes (id, name, path, kind) VALUES (?, ?, ?, ?)",
        ("main", "main", indexed, "function"),
    )

    page = render_report_html(tmp_path, con)

    assert str(tmp_path.resolve()) in page
    assert indexed in page


def test_render_empty_index_is_valid(temp_repo):
    tmp_path, con, _ = temp_repo

    page = render_report_html(tmp_path, con)

    assert page.startswith("<!DOCTYPE html>")
    assert '<meta charset="utf-8">' in page
    assert "<title>" in page
    assert "No indexed files." in page


def test_main_writes_report(temp_repo, tmp_path, monkeypatch):
    repo_path, _, _ = temp_repo
    output = tmp_path / "status.html"
    monkeypatch.setattr(
        sys,
        "argv",
        ["chronos", "report", "--html", str(output), "--repo", str(repo_path)],
    )

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 0
    assert output.exists()
    assert output.read_text(encoding="utf-8").startswith("<!DOCTYPE html>")


def test_main_write_failure_exits_nonzero(temp_repo, tmp_path, monkeypatch, capsys):
    repo_path, _, _ = temp_repo
    output_dir = tmp_path / "report-dir"
    output_dir.mkdir()
    monkeypatch.setattr(
        sys,
        "argv",
        ["chronos", "report", "--html", str(output_dir), "--repo", str(repo_path)],
    )

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code != 0
    assert "could not write report" in capsys.readouterr().err
