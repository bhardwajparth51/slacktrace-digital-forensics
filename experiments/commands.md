# Exact Forensic Commands Executed

## 1. Image Creation & Synthetic Evidence Seeding
```bash
mkfs.fat -F 32 -s 8 -S 512 -n SLACKTRACE --invariant -C /tmp/slacktrace_evidence/slacktrace_fat32_original.dd 271360
mcopy -i /tmp/slacktrace_evidence/slacktrace_fat32_original.dd inputs/predecessor.txt ::PREDEC.TXT
mdel  -i /tmp/slacktrace_evidence/slacktrace_fat32_original.dd ::PREDEC.TXT
mcopy -i /tmp/slacktrace_evidence/slacktrace_fat32_original.dd inputs/marker_target.txt ::MARKER.TXT
mcopy -i /tmp/slacktrace_evidence/slacktrace_fat32_original.dd inputs/small_note.txt ::SMALL.TXT
mcopy -i /tmp/slacktrace_evidence/slacktrace_fat32_original.dd inputs/non_multiple.txt ::NONMULT.TXT
mcopy -i /tmp/slacktrace_evidence/slacktrace_fat32_original.dd inputs/exact_cluster.bin ::EXACT.BIN
mcopy -i /tmp/slacktrace_evidence/slacktrace_fat32_original.dd inputs/binary_sample.bin ::BINARY.BIN
mcopy -i /tmp/slacktrace_evidence/slacktrace_fat32_original.dd inputs/residual_long.txt ::RESIDUAL.TXT
mcopy -o -i /tmp/slacktrace_evidence/slacktrace_fat32_original.dd inputs/residual_short.txt ::RESIDUAL.TXT
# Reset FSInfo FSI_Nxt_Free (0x1EC in sector 1) to 0xFFFFFFFF, then write REUSED.TXT:
mcopy -i /tmp/slacktrace_evidence/slacktrace_fat32_original.dd inputs/reused.txt ::REUSED.TXT
```

## 2. Preservation & Hash Verification
```bash
chmod 444 /tmp/slacktrace_evidence/slacktrace_fat32_original.dd
cp /tmp/slacktrace_evidence/slacktrace_fat32_original.dd /tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd
chmod 444 /tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd
sha256sum /tmp/slacktrace_evidence/slacktrace_fat32_original.dd /tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd
md5sum /tmp/slacktrace_evidence/slacktrace_fat32_original.dd /tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd
```

## 3. Sleuth Kit Analysis (ver 4.12.1)
```bash
fsstat /tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd
fls -r /tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd
istat /tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd 10
icat /tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd 10 > REUSED.TXT.logical
icat -s /tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd 10 > REUSED.TXT.with_slack
blkls -s /tmp/slacktrace_evidence/slacktrace_fat32_working_copy.dd > all_slack.bin
```
