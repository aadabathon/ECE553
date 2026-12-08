## Summary of GenAI use in Part 2

- **Tool:** Claude (Anthropic), model Claude Opus 5.5, in the Claude Code desktop app. Claude typed commands into the student's CAE Linux session through the Guacamole tab in Chrome (Claude in Chrome extension) and ran commands on the student's laptop. No other AI tools and no sub-agents were used.
- **What Claude did:**
  - read the Part 2 spec and planned the approach;
  - wrote every Part 2 script (`sgraph_extract.tcl`, `rank_ffs.py`, `synthesis_pscan.tcl`, `tmax_pscan.tcl`, `explore_k.sh`, `verify_pscan.tcl`);
  - ran the synthesis/ATPG design-space sweep on CAE and analyzed the results;
  - drafted the report (`shebani.docx`), `readme.txt`, and a study guide (`study_notes.md`) explaining the method and results.
- **What the student did:**
  - logged into CAE, handled password/Duo prompts, and ran the file copy;
  - decided to work solo and to have Claude carry out the implementation (exam-week time constraints), with the student studying the work afterward from the study guide;
  - chose the final submission option: run ATPG to completion (M ≈ 296) rather than truncating the pattern set to inflate M.
- **Prompts:** every prompt the student gave is reproduced verbatim below, together with Claude's replies and a log of the commands it ran.

---
