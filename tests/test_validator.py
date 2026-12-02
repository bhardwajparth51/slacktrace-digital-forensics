"""Unit tests for slacktrace.validator."""

from pathlib import Path

import pytest

from slacktrace.validator import format_hex_dump, search_markers, validate_slack_artifact


def test_marker_detection_and_classification(tmp_path: Path) -> None:
    artifact = tmp_path / "reused.slack"
    payload = b"\x00" * 10 + b"SLACKTRACE_TEST_MARKER_001" + b"\x00" * 10 + b"FORENSIC_RECOVERY_VALIDATION"
    artifact.write_bytes(payload)

    res = validate_slack_artifact(
        filename="REUSED.TXT",
        artifact_path=artifact,
        expected_slack_length=len(payload),
        markers=["SLACKTRACE_TEST_MARKER_001", "FORENSIC_RECOVERY_VALIDATION"],
    )
    assert res.length_matches is True
    assert res.classification == "Marker recovered"
    assert len(res.markers_found) == 2
    assert res.markers_found[0].offset == 10


def test_zeroed_slack_classification(tmp_path: Path) -> None:
    artifact = tmp_path / "zero.slack"
    artifact.write_bytes(b"\x00" * 2596)

    res = validate_slack_artifact(
        filename="NONMULT.TXT",
        artifact_path=artifact,
        expected_slack_length=2596,
        markers=["SLACKTRACE_TEST_MARKER_001"],
    )
    assert res.length_matches is True
    assert res.non_zero_bytes == 0
    assert res.classification == "No identifiable residual data"


def test_incorrect_artifact_length_marked_inconclusive(tmp_path: Path) -> None:
    artifact = tmp_path / "bad_len.slack"
    artifact.write_bytes(b"SLACKTRACE_TEST_MARKER_001")

    res = validate_slack_artifact(
        filename="BAD.TXT",
        artifact_path=artifact,
        expected_slack_length=4000,
        markers=["SLACKTRACE_TEST_MARKER_001"],
    )
    assert res.length_matches is False
    assert res.classification == "Inconclusive"


def test_missing_artifact_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        validate_slack_artifact("MISSING.TXT", tmp_path / "nope.slack", expected_slack_length=10)


def test_hex_dump_and_empty_marker_ignored() -> None:
    matches = search_markers(b"ABC", ["", "B"])
    assert len(matches) == 1
    assert matches[0].offset == 1

    dump = format_hex_dump(b"Hello\x00World!", max_bytes=12)
    assert "00000000: 48 65 6c 6c 6f 00 57 6f 72 6c 64 21" in dump
    assert "Hello.World!" in dump
