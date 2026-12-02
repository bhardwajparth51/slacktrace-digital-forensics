"""Deterministic JSON and CSV reporting for SlackTrace experiments."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Sequence

from .calculator import SlackCalculation
from .validator import ArtifactValidationResult


def generate_summary(
    calculations: Sequence[SlackCalculation],
    validations: Sequence[ArtifactValidationResult] = (),
) -> dict[str, object]:
    """Build an aggregate summary dictionary from calculations and validations."""
    total_logical = sum(item.logical_size for item in calculations)
    total_allocated = sum(item.allocated_size for item in calculations)
    total_slack = sum(item.cluster_slack for item in calculations)

    classification_counts: dict[str, int] = {}
    markers_recovered_total = 0
    for val in validations:
        classification_counts[val.classification] = (
            classification_counts.get(val.classification, 0) + 1
        )
        markers_recovered_total += len(val.markers_found)

    return {
        "total_files": len(calculations),
        "total_logical_bytes": total_logical,
        "total_allocated_bytes": total_allocated,
        "total_cluster_slack_bytes": total_slack,
        "validated_artifacts": len(validations),
        "markers_recovered_total": markers_recovered_total,
        "classifications": dict(sorted(classification_counts.items())),
    }


def write_json_report(
    output_path: str | Path,
    calculations: Sequence[SlackCalculation],
    validations: Sequence[ArtifactValidationResult] = (),
    metadata: dict[str, object] | None = None,
) -> Path:
    """Write deterministic JSON output containing summary, calculations, and validations."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "metadata": metadata or {},
        "summary": generate_summary(calculations, validations),
        "calculations": [calc.to_dict() for calc in calculations],
        "validations": [val.to_dict() for val in validations],
    }
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def write_csv_report(
    output_path: str | Path,
    calculations: Sequence[SlackCalculation],
    validations: Sequence[ArtifactValidationResult] = (),
) -> Path:
    """Write combined calculation and validation rows to a deterministic CSV file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    val_by_name = {val.filename: val for val in validations}

    fieldnames = [
        "filename",
        "logical_size",
        "cluster_size",
        "allocated_clusters",
        "allocated_size",
        "cluster_slack",
        "allocation_source",
        "actual_extracted_length",
        "length_matches",
        "non_zero_bytes",
        "markers_found_count",
        "classification",
        "artifact_sha256",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for calc in calculations:
            val = val_by_name.get(calc.filename)
            writer.writerow(
                {
                    "filename": calc.filename,
                    "logical_size": calc.logical_size,
                    "cluster_size": calc.cluster_size,
                    "allocated_clusters": calc.allocated_clusters,
                    "allocated_size": calc.allocated_size,
                    "cluster_slack": calc.cluster_slack,
                    "allocation_source": calc.allocation_source,
                    "actual_extracted_length": val.actual_extracted_length if val else "",
                    "length_matches": val.length_matches if val else "",
                    "non_zero_bytes": val.non_zero_bytes if val else "",
                    "markers_found_count": len(val.markers_found) if val else "",
                    "classification": val.classification if val else "",
                    "artifact_sha256": val.sha256 if val else "",
                }
            )
    return path
