import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    "continued_pin",
    [
        "\n          astral-sh/setup-uv@v10.0.1",
        "\n          'astral-sh/setup-uv@v10.0.1'",
        ' # updated pin\n\n          # setup action\n          "astral-sh/setup-uv@v10.0.1"',
    ],
    ids=["plain", "single-quoted", "double-quoted-with-comments"],
)
def test_reports_conflicting_pin_on_continuation_line(tmp_path, continued_pin):
    workflows = tmp_path / ".github" / "workflows"
    workflows.mkdir(parents=True)
    script = tmp_path / "tools" / "check-action-pins.py"
    script.parent.mkdir()
    shutil.copyfile(ROOT / "tools" / script.name, script)

    workflow = "on: push\njobs:\n  setup:\n    runs-on: ubuntu-latest\n    steps:\n"
    (workflows / "inline.yml").write_text(
        workflow + "      - uses: astral-sh/setup-uv@v5\n"
    )
    (workflows / "continued.yml").write_text(
        workflow + f"      - uses:{continued_pin}\n"
    )

    result = subprocess.run(
        [sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True,
    )

    assert result.returncode == 1, result.stdout + result.stderr
    assert "astral-sh/setup-uv is pinned to 2 different refs" in result.stderr
    assert ".github/workflows/inline.yml:6: @v5" in result.stderr
    assert ".github/workflows/continued.yml:6: @v10.0.1" in result.stderr
