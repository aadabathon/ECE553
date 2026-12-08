ECE 553 Fall 2026 -- Project Part 1: Test Generation for Full Scan (b14)
Name: Adam Shebani

FILES
  synthesis_fullscan.tcl  Design Vision (DC) script: reads b14.vhd, maps to SAED32 LVT,
                          inserts full scan (1 chain, mux-D flops), writes netlist + STIL
  tmax_fullscan.tcl       TetraMax script: scan DRC using the STIL protocol, stuck-at ATPG
                          on all faults (add_faults -all), writes binary patterns
  b14_fullscan.vg         full-scan gate-level netlist (output of synthesis_fullscan.tcl)
  b14_fullscan.stil       test protocol from DFT Compiler, used by TetraMax run_drc
  b14_pattern_fullscan.v  final test patterns, TetraMax binary format (479 patterns)

HOW TO RUN (CAE Linux). Run BOTH scripts from the SAME directory, which must contain:
  b14.vhd             cp /groupspace/course/fall2026/ece553-group1/b14.vhd .
  .synopsys_dc.setup  cp /groupspace/course/fall2026/ece553-group1/.synopsys_dc.setup .
                      (course setup: SAED32 LVT, tt corner, saed32lvt_tt0p85v25c.db)
  synthesis_fullscan.tcl, tmax_fullscan.tcl

  module load synopsys/suite
  1) Synthesis:  synopsys-run design_vision -no_gui -f synthesis_fullscan.tcl | tee synth_fullscan.log
                 -> b14_fullscan.vg, b14_fullscan.stil, b14_fullscan.ddc, reports/
  2) ATPG:       synopsys-run tmax -shell tmax_fullscan.tcl | tee tmax_fullscan.log
                 -> b14_pattern_fullscan.v
  (Outside the CAE container wrapper: design_vision -no_gui -f ... / tmax -shell ...)

DESIGN DETAILS
  clock = clock (rising edge); reset = reset (asynchronous, ACTIVE HIGH)
  scan ports created by the script: test_si, test_se (active high), test_so
  215 scan flip-flops in 1 chain; area after scan insertion = 14233.83

RESULTS
  28814 stuck-at faults; test coverage 99.89%; 479 patterns
  ATPG: abort_limit 1000, merge high, fill adjacent;
        run_atpg -optimize_patterns, then top-off run_atpg -auto_compression, then run_atpg

RE-SIMULATING THE PATTERNS (TetraMax, after run_drc and add_faults -all):
  set_patterns -external b14_pattern_fullscan.v
  run_simulation ; run_fault_sim ; report_summaries
  -> 479 patterns, 0 failing. Same 28396 faults detected. A fresh fault sim reports
     TC 98.74% only because it does not know the 331 faults that ATPG proved redundant
     (they stay in the denominator).
