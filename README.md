# SlackTrace — Comparative Study of Forensic Tools and Slack Space Analysis

**Capstone 1:** *Comparative Study of Forensic Tools and Slack Space Analysis Using FTK Imager, Autopsy, and Sleuth Kit.*

- **Author:** Parth Bhardwaj (Roll No.: `2301730289`)
- **Program:** B.Tech CSE AIML (Section E)
- **Course:** Cyber Crime Investigation & Digital Forensics
- **Submitted To:** Anuj Tiwari
- **GitHub Repository:** https://github.com/bhardwajparth51/slacktrace-digital-forensics

## Overview

SlackTrace investigates how **FTK Imager**, **Autopsy**, and **The Sleuth Kit (TSK)** identify, visualize, extract, and validate filesystem cluster slack. It combines:

1. **Controlled FAT32 Forensic Experiment:** A reproducible 265 MiB FAT32 disk image (`512`-byte sectors, `4,096`-byte clusters) containing 7 test files demonstrating both **negative** slack findings (zero-filled clusters when `FSInfo` `FSI_Nxt_Free` advances) and **positive** residual recovery (`REUSED.TXT`, where `icat -s` recovers 124 synthetic marker occurrences from a reused cluster).
2. **SlackTrace Analyzer (`src/slacktrace/`):** A modular, read-only Python 3.12 utility for cluster-slack calculation, artifact length validation, hexadecimal inspection, marker searching, SHA-256 hashing, and deterministic JSON/CSV reporting.
3. **Comparative Evaluation & Academic Report:** Side-by-side analysis of FTK Imager, Autopsy, and Sleuth Kit (`docs/tool-comparison.md`), 5-trial performance benchmarks (`experiments/results/sleuthkit_benchmarks.json`), and a 6-page academic report (`docs/Capstone1_Parth.docx` and `docs/Capstone1_Parth.pdf`).

## Assignment Objectives & Deliverable Mapping

| Assignment Requirement | Project Deliverable |
|---|---|
| 1. Research and compare at least two digital forensic tools | Compared **3 tools** (FTK Imager, Autopsy, The Sleuth Kit 4.12.1) in [docs/tool-comparison.md](docs/tool-comparison.md) |
| 2. Investigate slack identification, visualization, extraction & analysis | Documented across 11 dimensions in [docs/tool-comparison.md](docs/tool-comparison.md) and [docs/methodology.md](docs/methodology.md) |
| 3. Perform an actual slack space recovery experiment on a sample filesystem | Reproducible 265 MiB FAT32 experiment in [experiments/setup_experiment.sh](experiments/setup_experiment.sh) (`124` markers recovered in `REUSED.TXT`) |
| 4. Record screenshots, observations, and performance measurements | CLI logs in `evidence/logs/`, screenshot checklist in [evidence/screenshots/README.md](evidence/screenshots/README.md), 5-trial benchmarks in [experiments/results/sleuthkit_benchmarks.json](experiments/results/sleuthkit_benchmarks.json) |
| 5. Prepare a professional forensic comparison report | 6-page report in [docs/Capstone1_Parth.pdf](docs/Capstone1_Parth.pdf) and [docs/Capstone1_Parth.docx](docs/Capstone1_Parth.docx) with IEEE references ([docs/references.md](docs/references.md)) |
| 6. Submit the project through GitHub | Packaged with `src/`, `tests/`, `docs/`, `experiments/`, `evidence/`, and [verification_checklist.md](experiments/results/verification_checklist.md) |

## Key Findings & Benchmark Summary

- **Evidence Integrity (FAT32 265 MiB Raw DD):**
  - `SHA-256`: `9db8e886eca81f434df0a9d1f29d5b125e00ff35d99bc952fbac8bc92fea33d4`
  - `MD5`: `bd2af95ff78b8f3b22c709400997bb67`
- **Slack Extraction (`icat -s` + `SlackTrace Analyzer`):** Out of 7 test files (`8,346` logical B; `28,672` allocated B; `20,326` slack B), 6 files showed zero-filled or `0`-byte slack due to `FSInfo` `FSI_Nxt_Free` advancing sequentially, while `REUSED.TXT` (inode 10, reused Cluster 3) yielded **124 verified marker matches** in its `4,042`-byte slack region.
- **Sleuth Kit 4.12.1 Performance (5 Trials):** `fsstat` (`49.34 ms`), `fls -r` (`96.41 ms`), `istat 10` (`20.20 ms`), `icat -s 10` (`23.68 ms`), `blkls -s` (`27.04 ms`), and `slacktrace.cli` (`7.57 ms`, `33.4 KB` peak traced memory).

## Repository Structure

```text
slacktrace-digital-forensics/
├── README.md
├── LICENSE
├── requirements.txt
├── docs/
│   ├── methodology.md
│   ├── tool-comparison.md
│   ├── references.md
│   ├── Capstone1_Parth.docx
│   └── Capstone1_Parth.pdf
├── src/slacktrace/
│   ├── __init__.py
│   ├── calculator.py
│   ├── cli.py
│   ├── hashing.py
│   ├── reporting.py
│   └── validator.py
├── tests/
│   ├── test_calculator.py
│   ├── test_hashing.py
│   ├── test_reporting.py
│   └── test_validator.py
├── experiments/
│   ├── README.md
│   ├── commands.md
│   ├── sample_manifest.json
│   ├── setup_experiment.sh
│   └── results/
└── evidence/
    ├── extracted_artifacts/
    ├── logs/
    └── screenshots/
```

## Quick Start

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Run unit tests (18 tests)
PYTHONPATH=src .venv/bin/pytest -v

# Reproduce the FAT32 experiment (creates raw image in /tmp/slacktrace_evidence)
./experiments/setup_experiment.sh

# Run SlackTrace Analyzer on the experiment manifest
PYTHONPATH=src .venv/bin/python -m slacktrace.cli \
  --manifest experiments/sample_manifest.json \
  --json-out experiments/results/slacktrace_results.json \
  --csv-out experiments/results/slacktrace_results.csv
```
