# Phase 9 — Final Verification Checklist

| # | Verification Item | Status | Notes / Evidence |
|---|---|---|---|
| 1 | Run all Python unit tests | **Completed** | `pytest -v`: 18/18 passed in 0.42s |
| 2 | Verify cluster-slack calculations independently | **Completed** | Verified against `istat` sector counts & `icat -s` sizes (`experiments/results/slacktrace_results.csv`) |
| 3 | Validate all extracted artifact sizes | **Completed** | 7/7 artifacts match expected slack length (`length_matches: true`) |
| 4 | Recalculate evidence hashes | **Completed** | SHA-256 `9db8e886...` and MD5 `bd2af95f...` match between original & working copy (`evidence/logs/image_hashes.txt`) |
| 5 | Verify reported hash values | **Completed** | Manifest, logs, and report match `sha256sum` / `md5sum` outputs |
| 6 | Check screenshots correspond to actual tool operations | **Partially completed** | CLI logs & hex outputs verified; Windows GUI screenshots (FTK Imager, Autopsy) **Requires manual action** (`evidence/screenshots/README.md`) |
| 7 | Confirm comparison table matches documented capabilities | **Completed** | Cross-checked against Exterro FTK Imager, Autopsy, and Sleuth Kit 4.12.1 docs |
| 8 | Check bibliography entries are relevant & IEEE-formatted | **Completed** | 7 IEEE entries in `docs/references.md` (NIST SP 800-86, Carrier, Casey, Microsoft FAT32, TSK, Autopsy, Exterro) |
| 9 | Verify final report does not exceed 6 pages | **Completed** | `pypdf` verified `docs/Capstone1_Parth.pdf` = **6 pages** (natural flow with generous line/section spacing) |
| 10 | Ensure PDF and DOCX open and validate | **Completed** | `Capstone1_Parth.pdf` (19,608 B) and `.docx` (41,641 B) generated and parsed |
| 11 | Ensure GitHub repository structure is complete | **Completed** | `git init` initialized; `.gitignore` excludes `.venv/` and `*.dd` images |
| 12 | Check for unresolved placeholders | **Completed** | All student, course, faculty, date, and GitHub URL fields populated for Parth Bhardwaj (`2301730289`) |
