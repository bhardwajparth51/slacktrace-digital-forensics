"""Command-line entry point for SlackTrace Analyzer."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .calculator import SlackCalculation, calculate_cluster_slack
from .reporting import generate_summary, write_csv_report, write_json_report
from .validator import ArtifactValidationResult, validate_slack_artifact


def run_manifest(
    manifest_path: str | Path,
    json_out: str | Path | None = None,
    csv_out: str | Path | None = None,
) -> dict[str, object]:
    """Process a JSON experiment manifest and optionally write JSON/CSV reports."""
    manifest_file = Path(manifest_path)
    if not manifest_file.exists():
        raise FileNotFoundError(f"Manifest file not found: {manifest_file}")

    raw = json.loads(manifest_file.read_text(encoding="utf-8"))
    default_cluster_size = raw.get("cluster_size")
    markers = raw.get("markers", [])
    base_dir = manifest_file.parent

    calculations: list[SlackCalculation] = []
    validations: list[ArtifactValidationResult] = []

    for entry in raw.get("files", []):
        cluster_size = entry.get("cluster_size", default_cluster_size)
        calc = calculate_cluster_slack(
            filename=entry["filename"],
            logical_size=entry["logical_size"],
            cluster_size=cluster_size,
            allocated_size=entry.get("allocated_size"),
        )
        calculations.append(calc)

        artifact_rel = entry.get("slack_artifact_path")
        if artifact_rel:
            artifact_path = Path(artifact_rel)
            if not artifact_path.is_absolute():
                artifact_path = (base_dir / artifact_path).resolve()
            validations.append(
                validate_slack_artifact(
                    filename=entry["filename"],
                    artifact_path=artifact_path,
                    expected_slack_length=calc.cluster_slack,
                    markers=markers,
                )
            )

    if json_out:
        write_json_report(
            json_out,
            calculations,
            validations,
            metadata=raw.get("metadata", {}),
        )
    if csv_out:
        write_csv_report(csv_out, calculations, validations)

    return generate_summary(calculations, validations)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="slacktrace",
        description="Calculate and validate filesystem cluster slack from a manifest.",
    )
    parser.add_argument("--manifest", required=True, help="Path to sample_manifest.json")
    parser.add_argument("--json-out", help="Optional output path for JSON report")
    parser.add_argument("--csv-out", help="Optional output path for CSV report")
    args = parser.parse_args(argv)

    summary = run_manifest(args.manifest, json_out=args.json_out, csv_out=args.csv_out)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
