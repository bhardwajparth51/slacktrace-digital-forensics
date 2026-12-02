"""Read-only cryptographic hashing utilities for forensic verification."""

from __future__ import annotations

import hashlib
from pathlib import Path

_CHUNK_SIZE = 65536


def sha256_bytes(data: bytes) -> str:
    """Return the lowercase hexadecimal SHA-256 digest of ``data``."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(file_path: str | Path) -> str:
    """Compute the SHA-256 digest of a file using read-only streaming."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Cannot hash missing file: {path}")
    if not path.is_file():
        raise ValueError(f"Path is not a regular file: {path}")

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(_CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def compute_file_hashes(file_path: str | Path) -> dict[str, str]:
    """Compute SHA-256 and MD5 digests for a file in a single read-only pass."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Cannot hash missing file: {path}")
    if not path.is_file():
        raise ValueError(f"Path is not a regular file: {path}")

    sha256 = hashlib.sha256()
    md5 = hashlib.md5()
    with path.open("rb") as handle:
        while chunk := handle.read(_CHUNK_SIZE):
            sha256.update(chunk)
            md5.update(chunk)
    return {
        "sha256": sha256.hexdigest(),
        "md5": md5.hexdigest(),
    }
