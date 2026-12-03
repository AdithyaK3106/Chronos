"""Render a static HTML status report for a Chronos repository."""

from __future__ import annotations

import html
from pathlib import Path
import sqlite3


def render_report_html(repo_root: Path, con: sqlite3.Connection) -> str:
    """Return a self-contained HTML status page for the repository."""
    rows = con.execute(
        "SELECT DISTINCT path FROM code_nodes ORDER BY path"
    ).fetchall()
    paths = [row[0] for row in rows]

    repo_label = html.escape(str(repo_root.resolve()))
    if paths:
        file_items = "\n".join(
            f"      <li>{html.escape(path)}</li>" for path in paths
        )
        files_section = f"    <ul>\n{file_items}\n    </ul>"
    else:
        files_section = '    <p class="empty">No indexed files.</p>'

    return f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Chronos Report</title>
  </head>
  <body>
    <h1>Chronos Repository Report</h1>
    <p>Repository: <code>{repo_label}</code></p>
    <h2>Indexed files</h2>
{files_section}
  </body>
</html>
"""
