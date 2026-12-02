"""Unit tests for slacktrace.reporting and CLI manifest execution."""

import json
from pathlib import Path

from slacktrace.cli import run_manifest


def test_run_manifest_generates_deterministic_outputs(tmp_path: Path) -> None:
    artifact = tmp_path / "sample.slack"
    artifact.write_bytes(b"SLACKTRACE_TEST_MARKER_001" + b"\x00" * (2596 - 26))

    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "cluster_size": 4096,
                "markers": ["SLACKTRACE_TEST_MARKER_001"],
                "metadata": {"filesystem": "FAT32"},
                "files": [
                    {
                        "filename": "sample.txt",
                        "logical_size": 1500,
                        "allocated_size": 4096,
                        "slack_artifact_path": "sample.slack",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    json_out = tmp_path / "out.json"
    csv_out = tmp_path / "out.csv"
    summary = run_manifest(manifest, json_out=json_out, csv_out=csv_out)

    assert summary["total_files"] == 1
    assert summary["total_cluster_slack_bytes"] == 2596
    assert summary["markers_recovered_total"] == 1
    assert json_out.exists()
    assert csv_out.exists()
    csv_text = csv_out.read_text(encoding="utf-8")
    assert "sample.txt,1500,4096,1,4096,2596,filesystem_metadata,2596,True,26,1,Marker recovered" in csv_text
