"""Validation, hexadecimal inspection, and marker searching for extracted slack artifacts."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .hashing import sha256_bytes


@dataclass(frozen=True)
class MarkerMatch:
    """A synthetic marker occurrence found within a slack artifact."""

    marker: str
    offset: int
    length: int

    def to_dict(self) -> dict[str, int | str]:
        """Serialize match to dictionary."""
        return {
            "marker": self.marker,
            "offset": self.offset,
            "length": self.length,
        }


@dataclass(frozen=True)
class ArtifactValidationResult:
    """Verification outcome for a single extracted slack artifact."""

    filename: str
    artifact_path: str
    expected_slack_length: int
    actual_extracted_length: int
    length_matches: bool
    non_zero_bytes: int
    sha256: str
    markers_found: tuple[MarkerMatch, ...]
    classification: str
    hex_preview: str

    def to_dict(self) -> dict[str, object]:
        """Convert validation result to a JSON-serializable dictionary."""
        return {
            "filename": self.filename,
            "artifact_path": self.artifact_path,
            "expected_slack_length": self.expected_slack_length,
            "actual_extracted_length": self.actual_extracted_length,
            "length_matches": self.length_matches,
            "non_zero_bytes": self.non_zero_bytes,
            "sha256": self.sha256,
            "markers_found": [m.to_dict() for m in self.markers_found],
            "classification": self.classification,
            "hex_preview": self.hex_preview,
        }


def format_hex_dump(data: bytes, max_bytes: int = 256, bytes_per_line: int = 16) -> str:
    """Format ``data`` as a classic offset + hex + ASCII dump."""
    if max_bytes < 0:
        raise ValueError("max_bytes must be non-negative")
    if bytes_per_line <= 0:
        raise ValueError("bytes_per_line must be positive")

    slice_data = data[:max_bytes] if max_bytes > 0 else b""
    lines: list[str] = []
    for offset in range(0, len(slice_data), bytes_per_line):
        chunk = slice_data[offset : offset + bytes_per_line]
        hex_part = " ".join(f"{byte:02x}" for byte in chunk)
        ascii_part = "".join(chr(byte) if 32 <= byte <= 126 else "." for byte in chunk)
        lines.append(f"{offset:08x}: {hex_part:<{bytes_per_line * 3 - 1}}  {ascii_part}")
    if len(data) > len(slice_data):
        lines.append(f"... ({len(data) - len(slice_data)} additional bytes omitted)")
    return "\n".join(lines)


def search_markers(data: bytes, markers: Iterable[str]) -> tuple[MarkerMatch, ...]:
    """Find all non-overlapping occurrences of ``markers`` in ``data``."""
    matches: list[MarkerMatch] = []
    for marker in markers:
        if not marker:
            continue
        encoded = marker.encode("utf-8")
        start = 0
        while True:
            idx = data.find(encoded, start)
            if idx == -1:
                break
            matches.append(MarkerMatch(marker=marker, offset=idx, length=len(encoded)))
            start = idx + len(encoded)
    matches.sort(key=lambda m: (m.offset, m.marker))
    return tuple(matches)


def validate_slack_artifact(
    filename: str,
    artifact_path: str | Path,
    expected_slack_length: int,
    markers: Iterable[str] = (),
    hex_preview_bytes: int = 128,
) -> ArtifactValidationResult:
    """Validate an extracted slack artifact against expected length and synthetic markers."""
    if expected_slack_length < 0:
        raise ValueError(f"expected_slack_length must be non-negative, got {expected_slack_length}")

    path = Path(artifact_path)
    if not path.exists():
        raise FileNotFoundError(f"Slack artifact not found: {path}")
    if not path.is_file():
        raise ValueError(f"Slack artifact path is not a regular file: {path}")

    raw_bytes = path.read_bytes()
    actual_length = len(raw_bytes)
    length_matches = actual_length == expected_slack_length
    non_zero_bytes = sum(1 for byte in raw_bytes if byte != 0)
    matches = search_markers(raw_bytes, markers)

    if not length_matches:
        classification = "Inconclusive"
    elif matches:
        classification = "Marker recovered"
    elif non_zero_bytes == 0:
        classification = "No identifiable residual data"
    else:
        classification = "Successfully extracted"

    return ArtifactValidationResult(
        filename=filename,
        artifact_path=str(path),
        expected_slack_length=expected_slack_length,
        actual_extracted_length=actual_length,
        length_matches=length_matches,
        non_zero_bytes=non_zero_bytes,
        sha256=sha256_bytes(raw_bytes),
        markers_found=matches,
        classification=classification,
        hex_preview=format_hex_dump(raw_bytes, max_bytes=hex_preview_bytes),
    )
