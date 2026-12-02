# Screenshots and Visual Evidence Checklist

In accordance with forensic authenticity rules, **no artificial or simulated GUI screenshots are included**. All CLI and Python outputs were genuinely executed on Linux WSL2 and are preserved verbatim in `evidence/logs/` and `experiments/results/`.

Windows GUI screenshots for FTK Imager and Autopsy require manual capture on a Windows host using the verified image `/tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd` (copied to a Windows path).

| Fig. | Recommended Screenshot | Tool | Status | Evidence / Placeholder Note |
|---|---|---|---|---|
| Fig. 1 | Forensic laboratory environment | WSL2 / Windows | CLI Verified | Terminal environment documented in `evidence/logs/fsstat.txt` |
| Fig. 2 | Test filesystem containing sample files | `fls` / Explorer | CLI Verified | Directory listing captured in `evidence/logs/fls.txt` |
| Fig. 3 | FTK Imager evidence image loaded | FTK Imager (Win) | Requires Manual Action | Load `slacktrace_fat32_working_copy.dd` as Image File |
| Fig. 4 | FTK Imager file metadata & hex inspection | FTK Imager (Win) | Requires Manual Action | Inspect `REUSED.TXT` properties and Hex Viewer at offset `0x36` |
| Fig. 5 | Autopsy slack-file visibility options | Autopsy 4.23.1 (Win) | **Completed** | Saved as `fig5_autopsy_options_slack_visibility.png` & embedded in report |
| Fig. 6 | Autopsy filesystem analysis & `-slack` recovery | Autopsy 4.23.1 (Win) | **Completed** | Saved as `fig6_autopsy_reused_slack_recovery.png` & embedded in report |
| Fig. 7 | Sleuth Kit filesystem identification | `fsstat` | CLI Verified | Full output in `evidence/logs/fsstat.txt` |
| Fig. 8 | Sleuth Kit metadata inspection | `istat` | CLI Verified | Full output in `evidence/logs/istat_all.txt` |
| Fig. 9 | Slack extraction command and output | `icat -s` | CLI Verified | Commands in `evidence/logs/icat_slack_commands.log` |
| Fig. 10 | Recovered marker in hexadecimal output | `xxd` / SlackTrace | CLI Verified | Hex preview recorded in `experiments/results/slacktrace_results.json` |
| Fig. 11 | Python analysis output | SlackTrace Analyzer | CLI Verified | Output in `experiments/results/slacktrace_results.json` & `.csv` |
| Fig. 12 | Final comparative results | Report / Benchmark | CLI Verified | Benchmarks in `experiments/results/sleuthkit_benchmarks.json` |
