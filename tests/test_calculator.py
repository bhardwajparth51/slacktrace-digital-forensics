"""Unit tests for slacktrace.calculator."""

from pathlib import Path

import pytest

from slacktrace.calculator import calculate_cluster_slack, inspect_file_size


def test_zero_length_file() -> None:
    res = calculate_cluster_slack("empty.txt", logical_size=0, cluster_size=4096)
    assert res.allocated_clusters == 0
    assert res.allocated_size == 0
    assert res.cluster_slack == 0
    assert res.allocation_source == "theoretical_ceiling"


def test_exact_cluster_multiple() -> None:
    res = calculate_cluster_slack("exact.bin", logical_size=4096, cluster_size=4096)
    assert res.allocated_clusters == 1
    assert res.allocated_size == 4096
    assert res.cluster_slack == 0


def test_smaller_than_one_cluster() -> None:
    res = calculate_cluster_slack("sample.txt", logical_size=1500, cluster_size=4096)
    assert res.allocated_clusters == 1
    assert res.allocated_size == 4096
    assert res.cluster_slack == 2596


def test_larger_than_one_cluster() -> None:
    res = calculate_cluster_slack("multi.bin", logical_size=5000, cluster_size=4096)
    assert res.allocated_clusters == 2
    assert res.allocated_size == 8192
    assert res.cluster_slack == 3192


def test_explicit_metadata_allocated_size_used_directly() -> None:
    res = calculate_cluster_slack(
        "prealloc.dat",
        logical_size=1500,
        cluster_size=4096,
        allocated_size=8192,
    )
    assert res.allocated_clusters == 2
    assert res.allocated_size == 8192
    assert res.cluster_slack == 6692
    assert res.allocation_source == "filesystem_metadata"


@pytest.mark.parametrize("bad_cluster", [0, -512, True])
def test_invalid_cluster_sizes(bad_cluster: int | bool) -> None:
    with pytest.raises(ValueError):
        calculate_cluster_slack("a.txt", logical_size=100, cluster_size=bad_cluster)  # type: ignore[arg-type]


def test_invalid_allocated_size_raises() -> None:
    with pytest.raises(ValueError):
        calculate_cluster_slack("a.txt", logical_size=1500, cluster_size=4096, allocated_size=4000)
    with pytest.raises(ValueError):
        calculate_cluster_slack("a.txt", logical_size=5000, cluster_size=4096, allocated_size=4096)


def test_inspect_file_size_and_missing_file(tmp_path: Path) -> None:
    sample = tmp_path / "data.bin"
    sample.write_bytes(b"abc123")
    assert inspect_file_size(sample) == 6

    with pytest.raises(FileNotFoundError):
        inspect_file_size(tmp_path / "missing.bin")
