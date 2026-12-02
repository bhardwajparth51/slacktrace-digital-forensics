"""SlackTrace Analyzer: Cluster slack calculation, artifact validation, and reporting."""

from .calculator import SlackCalculation, calculate_cluster_slack, inspect_file_size
from .hashing import compute_file_hashes, sha256_bytes, sha256_file
from .reporting import generate_summary, write_csv_report, write_json_report
from .validator import (
    ArtifactValidationResult,
    MarkerMatch,
    format_hex_dump,
    search_markers,
    validate_slack_artifact,
)

__all__ = [
    "ArtifactValidationResult",
    "MarkerMatch",
    "SlackCalculation",
    "calculate_cluster_slack",
    "compute_file_hashes",
    "format_hex_dump",
    "generate_summary",
    "inspect_file_size",
    "search_markers",
    "sha256_bytes",
    "sha256_file",
    "validate_slack_artifact",
    "write_csv_report",
    "write_json_report",
]
