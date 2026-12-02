# Experimental Methodology and Theoretical Foundations

## 1. Slack Space Theory

Digital storage media are addressed in fixed-size physical or logical **sectors** (typically 512 bytes or 4096 bytes), while filesystems allocate storage to files in **clusters** (also called allocation units or blocks) composed of a power-of-two number of contiguous sectors.

- **Logical File Size:** The exact number of bytes of actual file data recorded in the directory entry or inode.
- **Allocated File Size:** The total byte capacity of all clusters assigned to the file:
  $$\text{Allocated Size} = \lceil \text{Logical Size} / \text{Cluster Size} \rceil \times \text{Cluster Size}$$
- **Cluster Slack (File Slack):** The unused portion of the final allocated cluster:
  $$\text{Cluster Slack} = \text{Allocated Size} - \text{Logical Size}$$
- **RAM Slack vs. Drive Slack:** Historically (e.g., MS-DOS / early Windows), *RAM slack* referred to the bytes from the end of the file to the end of its last occupied sector (once padded with kernel/memory buffer contents, now zero-padded by modern OSes), whereas *drive slack* refers to any remaining completely unused sectors in the final allocated cluster.
- **Slack Space vs. Unallocated Space:** File slack belongs to an **allocated** file's cluster chain and is inaccessible via standard OS file-read APIs. **Unallocated space** consists of clusters not currently assigned to any active file or directory.

Residual data from a previously deleted file survives in file slack **only** if:
1. The filesystem/OS does not zero-fill newly allocated clusters on write, and
2. The cluster allocator reuses a previously occupied cluster for a smaller file, and
3. The underlying storage controller (e.g., SSD TRIM/discard) has not erased the blocks.

## 2. Laboratory Configuration

- **Host Environment:** Ubuntu 24.04 on WSL2 (`Linux 6.18.58.1-microsoft-standard-WSL2 x86_64`)
- **Filesystem Under Test:** FAT32 (`mkfs.fat 4.2`, `--invariant`, volume label `SLACKTRACE`)
- **Geometry:** 512-byte sectors, 8 sectors/cluster (4,096-byte clusters), 271,360 × 1024-byte blocks (277,872,640 bytes / 265 MiB)
- **Forensic & Utility Versions:**
  - The Sleuth Kit `4.12.1` (`fsstat`, `fls`, `istat`, `icat`, `blkls`)
  - GNU `mtools 4.0.43` (`mcopy`, `mdel`)
  - Python `3.12.3` (`SlackTrace Analyzer`)
  - Windows GUI Tools (Documented / Manual Execution Checklist): FTK Imager (Exterro) and Autopsy (Sleuth Kit Labs)

## 3. Evidence Generation & Acquisition

1. Created `slacktrace_fat32_original.dd` (265 MiB, 4,096-byte clusters).
2. Wrote `PREDEC.TXT` (3,800 bytes containing `SLACKTRACE_RESIDUAL_MARKER_002_FORENSIC_RECOVERY_VALIDATION_`) to Cluster 3 (sectors 1112–1119), then deleted it with `mdel`.
3. Wrote `MARKER.TXT` (70 B), `SMALL.TXT` (72 B), `NONMULT.TXT` (1,500 B), `EXACT.BIN` (4,096 B), and `BINARY.BIN` (2,500 B). Because `FSInfo` `FSI_Nxt_Free` advanced sequentially, these files received fresh zero-filled clusters (sectors 1120–1156) rather than Cluster 3.
4. Wrote `RESIDUAL.TXT` (3,800 B) and overwrote it with `mcopy -o` (54 B); `mtools` allocated a new cluster (sector 1168), leaving the prior data in unallocated sector 1160.
5. Reset `FSInfo` `FSI_Nxt_Free` (`0xFFFFFFFF` at offset `512 + 492`) to simulate a full-scan FAT allocator / wrapped volume, then wrote `REUSED.TXT` (54 B), which reused Cluster 3 (sector 1112).
6. Preserved `slacktrace_fat32_original.dd` as read-only (`chmod 444`) and created a verified working copy `slacktrace_fat32_working_copy.dd` (`chmod 444`):
   - **SHA-256:** `9db8e886eca81f434df0a9d1f29d5b125e00ff35d99bc952fbac8bc92fea33d4`
   - **MD5:** `bd2af95ff78b8f3b22c709400997bb67`
