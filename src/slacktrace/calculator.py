"""Cluster allocation and file slack calculation utilities."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SlackCalculation:
    """Deterministic result of a cluster-slack calculation."""

    filename: str
    logical_size: int
    cluster_size: int
    allocated_clusters: int
    allocated_size: int
    cluster_slack: int
    allocation_source: str

    def to_dict(self) -> dict[str, int | str]:
        """Convert calculation result to a JSON-serializable dictionary."""
        return {
            "filename": self.filename,
            "logical_size": self.logical_size,
            "cluster_size": self.cluster_size,
            "allocated_clusters": self.allocated_clusters,
            "allocated_size": self.allocated_size,
            "cluster_slack": self.cluster_slack,
            "allocation_source": self.allocation_source,
        }


def inspect_file_size(file_path: str | Path) -> int:
    """Return the logical byte size of an existing regular file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Input file does not exist: {path}")
    if not path.is_file():
        raise ValueError(f"Input path is not a regular file: {path}")
    return path.stat().st_size


def calculate_cluster_slack(
    filename: str,
    logical_size: int,
    cluster_size: int,
    allocated_size: int | None = None,
) -> SlackCalculation:
    """Calculate cluster slack from logical size, cluster size, and optional metadata.

    When ``allocated_size`` is provided (e.g., from filesystem metadata such as
    Sleuth Kit ``istat``), it is validated and used directly rather than inferred.
    When ``allocated_size`` is omitted, allocation is computed as
    ``ceil(logical_size / cluster_size) * cluster_size``.
    """
    if not filename or not filename.strip():
        raise ValueError("filename must be a non-empty string")
    if isinstance(logical_size, bool) or logical_size < 0:
        raise ValueError(f"logical_size must be a non-negative integer, got {logical_size!r}")
    if isinstance(cluster_size, bool) or cluster_size <= 0:
        raise ValueError(f"cluster_size must be a positive integer, got {cluster_size!r}")

    if allocated_size is not None:
        if isinstance(allocated_size, bool) or allocated_size < 0:
            raise ValueError(f"allocated_size must be a non-negative integer, got {allocated_size!r}")
        if allocated_size % cluster_size != 0:
            raise ValueError(
                f"allocated_size ({allocated_size}) must be an exact multiple of "
                f"cluster_size ({cluster_size})"
            )
        if allocated_size < logical_size:
            raise ValueError(
                f"allocated_size ({allocated_size}) cannot be smaller than "
                f"logical_size ({logical_size})"
            )
        resolved_allocated = allocated_size
        allocated_clusters = resolved_allocated // cluster_size
        source = "filesystem_metadata"
    else:
        allocated_clusters = 0 if logical_size == 0 else math.ceil(logical_size / cluster_size)
        resolved_allocated = allocated_clusters * cluster_size
        source = "theoretical_ceiling"

    cluster_slack = resolved_allocated - logical_size
    return SlackCalculation(
        filename=filename,
        logical_size=logical_size,
        cluster_size=cluster_size,
        allocated_clusters=allocated_clusters,
        allocated_size=resolved_allocated,
        cluster_slack=cluster_slack,
        allocation_source=source,
    )
