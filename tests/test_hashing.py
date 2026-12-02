"""Unit tests for slacktrace.hashing."""

import hashlib
from pathlib import Path

import pytest

from slacktrace.hashing import compute_file_hashes, sha256_bytes, sha256_file


def test_sha256_bytes_and_file(tmp_path: Path) -> None:
    data = b"SLACKTRACE_HASH_TEST_PAYLOAD"
    expected_sha256 = hashlib.sha256(data).hexdigest()
    expected_md5 = hashlib.md5(data).hexdigest()

    file_path = tmp_path / "payload.bin"
    file_path.write_bytes(data)

    assert sha256_bytes(data) == expected_sha256
    assert sha256_file(file_path) == expected_sha256
    assert compute_file_hashes(file_path) == {
        "sha256": expected_sha256,
        "md5": expected_md5,
    }


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        sha256_file(tmp_path / "missing.bin")
    with pytest.raises(FileNotFoundError):
        compute_file_hashes(tmp_path / "missing.bin")
