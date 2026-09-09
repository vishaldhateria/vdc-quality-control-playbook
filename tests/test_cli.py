import json
from pathlib import Path

from vdc_quality.cli import run


def test_cli_writes_report(tmp_path: Path) -> None:
    output = tmp_path / "report.json"
    code = run(
        [
            "evaluate",
            "--model",
            "examples/model-elements.json",
            "--rules",
            "examples/rule-pack-v1.1.0.json",
            "--waivers",
            "examples/waivers.json",
            "--remediations",
            "examples/remediations.json",
            "--at",
            "2026-01-15T12:00:00Z",
            "--output",
            str(output),
        ]
    )
    assert code == 0
    result = json.loads(output.read_text())
    assert result["gate"]["decision"] == "REVIEW"
