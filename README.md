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
3. **Comparative Evaluation & Academic Report:** A 6-page academic report in both DOCX and PDF formats (`docs/Capstone1_Parth.docx` and `docs/Capstone1_Parth.pdf`).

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
