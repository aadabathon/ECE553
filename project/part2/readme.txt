ECE 553 Fall 2026 - Project Part 2: Partial Scan for b14
Name: Adam Shebani (individual submission, no group)

Submitted design
  One scan chain with ONE scan flop: test_si -> state_reg -> test_so.
  The other 214 flip-flops are plain (non-scan) DFFARX1 cells.
  ATPG: TetraMax fast-sequential ATPG with up to 10 capture cycles per pattern.
  Results: TC = 73.26 %, A = 13524.49, N = 125  ->  M = TC/(A/14233 x N/480) = 296.1

Files
  b14_pscan.vg          partial-scan netlist written by Design Vision
  b14_pscan.stil        test protocol (STIL) for TetraMax DRC
  b14_pattern_pscan.v   final test patterns, binary format
  synthesis_pscan.tcl   partial-scan synthesis script (design_vision)
  tmax_pscan.tcl        ATPG script (TetraMax)
  sgraph_extract.tcl    exploration: dumps the flip-flop S-graph (design_vision)
  rank_ffs.py           exploration: ranks the flops from the S-graph (python3)
  explore_k.sh          exploration: sweeps K and capture cycles, logs TC/A/N/M
  results.csv           every design point explored by explore_k.sh
  verify_pscan.tcl      optional check: re-simulates b14_pattern_pscan.v from scratch
  shebani.docx          report
  ece553_part2_genai_transcript.md   AI-usage document (GenAI disclosure)

How to run (UW CAE Linux; all steps from the SAME folder)
  0. module load synopsys/suite
     Put b14.vhd and the course .synopsys_dc.setup in the folder with the scripts.
  1. synopsys-run design_vision -no_gui -f synthesis_pscan.tcl | tee synth_pscan.log
       -> b14_pscan.vg, b14_pscan.stil, reports/ (A = "Total area" in
          reports/area_pscan.rpt)                                   (~1 min)
  2. synopsys-run tmax -shell tmax_pscan.tcl | tee tmax_pscan.log
       -> b14_pattern_pscan.v; TC and N are in the summary at the end of the log
                                                                    (~1-2 min)
  3. (optional) synopsys-run tmax -shell verify_pscan.tcl < /dev/null | tee verify_pscan.log
  Outside CAE, drop the "synopsys-run" wrapper (design_vision / tmax directly).
  synthesis_pscan.tcl builds the submitted design (only state_reg scanned) unless
  a file scan_ffs.txt is present in the folder; that hook is used by explore_k.sh.

Design exploration (optional; same folder, also needs python3)
  synopsys-run design_vision -no_gui -f sgraph_extract.tcl     -> sgraph.txt
  python3 rank_ffs.py                          -> ranking_fvs.txt, ranking_fanout.txt
  chmod +x explore_k.sh
  RANK=fanout CCS="4 6 8 10" ./explore_k.sh 1 2 4 8 16 33     -> runs/, results.csv
  For each K, explore_k.sh makes runs/<rank>_kNNN/, writes the top-K flops of the
  ranking to scan_ffs.txt there, synthesizes with synthesis_pscan.tcl, runs
  tmax_pscan.tcl once per capture-cycle setting (CC env var; ABORT=100 for speed),
  and appends rank, K, CC, TC, A, N, M to results.csv.
