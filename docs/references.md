# IEEE-Style References and Bibliography

1. **[R1]** National Institute of Standards and Technology (NIST), *Guide to Integrating Forensic Techniques into Incident Response*, NIST Special Publication 800-86, Aug. 2006. [Online]. Available: https://csrc.nist.gov/publications/detail/sp/800-86/final (Accessed: Dec. 2, 2026).
   *Technical finding:* Formally defines slack space as "the unused space in a file allocation block or memory page that may hold residual data," and emphasizes bit-stream forensic imaging over logical file copies to preserve slack regions.

2. **[R2]** B. Carrier, *File System Forensic Analysis*. Boston, MA, USA: Addison-Wesley Professional, 2005.
   *Technical finding:* Establishes the structural distinction between FAT/NTFS cluster allocation, sector boundaries, RAM slack, drive slack, and unallocated space, and documents Sleuth Kit's low-level filesystem parsing model.

3. **[R3]** E. Casey, *Digital Evidence and Computer Crime: Forensic Science, Computers, and the Internet*, 3rd ed. Waltham, MA, USA: Academic Press, 2011.
   *Technical finding:* Details how residual fragments from previously deleted files or memory buffers persist in file slack and outlines forensic verification and chain-of-custody standards.

4. **[R4]** Microsoft Corporation, *Microsoft Extensible Firmware Initiative FAT32 File System Specification (fatgen103.doc)*, Dec. 2000. [Online]. Available: https://learn.microsoft.com/en-us/windows/win32/fileio/fat32-file-system (Accessed: Dec. 2, 2026).
   *Technical finding:* Specifies 32-bit FAT entries (28-bit cluster addresses), minimum 65,525 clusters for FAT32, and the `FSInfo` `FSI_Nxt_Free` hint that governs whether newly created files reuse freed clusters or advance to subsequent free clusters.

5. **[R5]** B. Carrier, "The Sleuth Kit (TSK) — icat and blkls Manual Pages," *The Sleuth Kit Documentation*, ver. 4.12.1. [Online]. Available: https://www.sleuthkit.org/sleuthkit/man/icat.html (Accessed: Dec. 2, 2026).
   *Technical finding:* Documents `icat -s` for including file slack space in inode-based extraction and `blkls -s` for extracting volume-wide slack space blocks.

6. **[R6]** Basis Technology / Sleuth Kit Labs, "Autopsy User Documentation — Viewing Slack Files," *Autopsy User Guide*. [Online]. Available: https://sleuthkit.org/autopsy/docs/user-docs/ (Accessed: Dec. 2, 2026).
   *Technical finding:* Explains that Autopsy uses The Sleuth Kit engine to expose file slack as virtual `-slack` items in the data source tree (configurable via *Tools > Options > Views*) and supports right-click *Extract File(s)*.

7. **[R7]** Exterro (formerly AccessData), *FTK Imager User Guide*. [Online]. Available: https://www.exterro.com/ftk-imager (Accessed: Dec. 2, 2026).
   *Technical finding:* Documents bit-for-bit forensic image acquisition (Raw/DD, E01, SMART), built-in Hex Viewer and Hex Value Interpreter, and the limitation that FTK Imager is an acquisition/preview tool rather than a dedicated automated slack-carving suite (logical `.ad1` exports omit slack space).
