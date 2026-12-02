#!/usr/bin/env bash
set -euo pipefail

# Reproducible FAT32 Slack Space Experiment (SlackTrace)
# Requires: mkfs.fat (dosfstools), mcopy/mdel (mtools), fsstat/fls/istat/icat/blkls (Sleuth Kit), python3

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK_DIR="${1:-/tmp/slacktrace_evidence}"
INPUT_DIR="${WORK_DIR}/inputs"
ORIG_IMG="${WORK_DIR}/slacktrace_fat32_original.dd"
COPY_IMG="${WORK_DIR}/slacktrace_fat32_working_copy.dd"

LOGS_DIR="${REPO_ROOT}/evidence/logs"
ARTIFACTS_DIR="${REPO_ROOT}/evidence/extracted_artifacts"
RESULTS_DIR="${REPO_ROOT}/experiments/results"

mkdir -p "${INPUT_DIR}" "${LOGS_DIR}" "${ARTIFACTS_DIR}" "${RESULTS_DIR}"
rm -f "${ORIG_IMG}" "${COPY_IMG}"

# 1. Generate deterministic synthetic test files
python3 - << 'EOF' "${INPUT_DIR}"
import sys
from pathlib import Path

out = Path(sys.argv[1])
pred = ("SLACKTRACE_RESIDUAL_MARKER_002_FORENSIC_RECOVERY_VALIDATION_" * 70)[:3800]
(out / "predecessor.txt").write_bytes(pred.encode("ascii"))

(out / "small_note.txt").write_bytes(
    b"SLACKTRACE_TEST_MARKER_001: Small text file for cluster slack analysis.\n"
)
(out / "non_multiple.txt").write_bytes(
    (b"SLACKTRACE_TEST_MARKER_002: Non-cluster-multiple file. " * 30)[:1500]
)
(out / "exact_cluster.bin").write_bytes(
    (b"EXACT_CLUSTER_MULTIPLE_4096_BYTES_" * 128)[:4096]
)
binary_data = (
    b"\x89PNG\r\n\x1a\n"
    + b"\x00\xff\xaa\x55" * 500
    + b"FORENSIC_RECOVERY_VALIDATION_BIN"
    + b"\xde\xad\xbe\xef" * 115
)[:2500]
(out / "binary_sample.bin").write_bytes(binary_data)

(out / "marker_target.txt").write_bytes(
    b"SLACKTRACE_TEST_MARKER_001|FORENSIC_RECOVERY_VALIDATION|ActivePayload\n"
)
(out / "residual_long.txt").write_bytes(
    (b"SLACKTRACE_RESIDUAL_DATA_003_FORENSIC_VALIDATION_" * 80)[:3800]
)
(out / "residual_short.txt").write_bytes(
    b"SLACKTRACE_TEST_MARKER_002: Shorter replacement file.\n"
)
(out / "reused.txt").write_bytes(
    b"SLACKTRACE_TEST_MARKER_003|ReusedClusterActivePayload\n"
)
EOF

# 2. Create 265 MiB FAT32 image (512 B/sector, 8 sectors/cluster = 4096 B/cluster)
mkfs.fat -F 32 -s 8 -S 512 -n SLACKTRACE --invariant -C "${ORIG_IMG}" 271360

# 3. Populate files and simulate controlled deletion + cluster reuse
mcopy -i "${ORIG_IMG}" "${INPUT_DIR}/predecessor.txt" ::PREDEC.TXT
mdel  -i "${ORIG_IMG}" ::PREDEC.TXT

mcopy -i "${ORIG_IMG}" "${INPUT_DIR}/marker_target.txt" ::MARKER.TXT
mcopy -i "${ORIG_IMG}" "${INPUT_DIR}/small_note.txt"    ::SMALL.TXT
mcopy -i "${ORIG_IMG}" "${INPUT_DIR}/non_multiple.txt"  ::NONMULT.TXT
mcopy -i "${ORIG_IMG}" "${INPUT_DIR}/exact_cluster.bin" ::EXACT.BIN
mcopy -i "${ORIG_IMG}" "${INPUT_DIR}/binary_sample.bin" ::BINARY.BIN

mcopy -i "${ORIG_IMG}" "${INPUT_DIR}/residual_long.txt"  ::RESIDUAL.TXT
mcopy -o -i "${ORIG_IMG}" "${INPUT_DIR}/residual_short.txt" ::RESIDUAL.TXT

# Reset FSInfo FSI_Nxt_Free (offset 0x1EC in sector 1) to 0xFFFFFFFF to simulate
# full-scan FAT allocation reusing the freed Cluster 3 (sector 1112)
python3 - << 'EOF' "${ORIG_IMG}"
import struct, sys
from pathlib import Path

img = Path(sys.argv[1])
data = bytearray(img.read_bytes())
struct.pack_into("<I", data, 512 + 492, 0xFFFFFFFF)
img.write_bytes(data)
EOF

mcopy -i "${ORIG_IMG}" "${INPUT_DIR}/reused.txt" ::REUSED.TXT

# 4. Preserve original image read-only and create verified working copy
chmod 444 "${ORIG_IMG}"
cp "${ORIG_IMG}" "${COPY_IMG}"
chmod 444 "${COPY_IMG}"

{
  echo "# Acquisition & Verification Hashes ($(date -u +%Y-%m-%dT%H:%M:%SZ))"
  echo "sha256sum:"
  sha256sum "${ORIG_IMG}" "${COPY_IMG}"
  echo "md5sum:"
  md5sum "${ORIG_IMG}" "${COPY_IMG}"
} > "${LOGS_DIR}/image_hashes.txt"

# 5. Sleuth Kit inspection on verified working copy
fsstat "${COPY_IMG}" > "${LOGS_DIR}/fsstat.txt"
fls -r "${COPY_IMG}" > "${LOGS_DIR}/fls.txt"

: > "${LOGS_DIR}/istat_all.txt"
for inode in 4 5 6 7 8 9 10; do
  echo "=== istat ${inode} ===" >> "${LOGS_DIR}/istat_all.txt"
  istat "${COPY_IMG}" "${inode}" >> "${LOGS_DIR}/istat_all.txt"
done

# 6. Extract logical content and cluster slack via icat / icat -s
: > "${LOGS_DIR}/icat_slack_commands.log"
extract_file() {
  local inode="$1"
  local name="$2"
  local logical_size="$3"
  local allocated_size="$4"

  echo "\$ icat ${COPY_IMG} ${inode} > ${name}.logical" >> "${LOGS_DIR}/icat_slack_commands.log"
  icat "${COPY_IMG}" "${inode}" > "${ARTIFACTS_DIR}/${name}.logical"
  echo "\$ icat -s ${COPY_IMG} ${inode} > ${name}.with_slack (sliced to ${name}.slack)" >> "${LOGS_DIR}/icat_slack_commands.log"
  icat -s "${COPY_IMG}" "${inode}" > "${WORK_DIR}/${name}.with_slack"

  python3 - << 'PYEOF' "${WORK_DIR}/${name}.with_slack" "${ARTIFACTS_DIR}/${name}.slack" "${logical_size}" "${allocated_size}"
import sys
from pathlib import Path
src = Path(sys.argv[1]).read_bytes()
dst = Path(sys.argv[2])
logical = int(sys.argv[3])
allocated = int(sys.argv[4])
dst.write_bytes(src[logical:allocated])
PYEOF
}

extract_file 4  "MARKER.TXT"   70   4096
extract_file 5  "SMALL.TXT"    72   4096
extract_file 6  "NONMULT.TXT"  1500 4096
extract_file 7  "EXACT.BIN"    4096 4096
extract_file 8  "BINARY.BIN"   2500 4096
extract_file 9  "RESIDUAL.TXT" 54   4096
extract_file 10 "REUSED.TXT"   54   4096

sha256sum "${ARTIFACTS_DIR}"/* > "${LOGS_DIR}/artifact_hashes.txt"
echo "Experiment completed successfully."
