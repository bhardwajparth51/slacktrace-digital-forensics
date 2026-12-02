# Experimental Setup and Reproduction Guide

This directory contains the reproducible FAT32 slack-space experiment, manifest, and verified results.

## Quick Reproduction (Linux / WSL2)

1. Ensure `dosfstools` (`mkfs.fat`), `mtools` (`mcopy`, `mdel`), `sleuthkit` (`fsstat`, `fls`, `istat`, `icat`, `blkls`), and Python 3.12+ are available.
2. Run the experiment script (writes the 265 MiB disk image to `/tmp/slacktrace_evidence/` so no large binary is committed to Git):
   ```bash
   ./experiments/setup_experiment.sh
   ```
3. Run SlackTrace Analyzer to validate the extracted slack artifacts:
   ```bash
   PYTHONPATH=src python3 -m slacktrace.cli \
     --manifest experiments/sample_manifest.json \
     --json-out experiments/results/slacktrace_results.json \
     --csv-out experiments/results/slacktrace_results.csv
   ```
4. Inspect `experiments/results/slacktrace_results.csv` and `evidence/logs/` for verified hashes, `istat` metadata, and recovered markers.
