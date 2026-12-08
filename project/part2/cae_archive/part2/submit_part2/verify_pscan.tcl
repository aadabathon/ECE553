# verify_pscan.tcl -- ECE553 F26 Project Part 2: re-read the binary pattern file and
# fault-simulate it from scratch (what an external tester / grader does).
# Run from the same folder, after tmax_pscan.tcl:
#   synopsys-run tmax -shell verify_pscan.tcl < /dev/null | tee verify_pscan.log
# Expect: 0 simulation mismatches, and the same detected-fault count as tmax_pscan.log.
read_netlist b14_pscan.vg
read_netlist /srv/auto/apps/saed32_edk/2023/lib/stdcell_lvt/verilog/saed32nm_lvt.v -library
run_build_model b14
set_drc b14_pscan.stil
run_drc
set_faults -model stuck
add_faults -all
# the patterns use up to 10 capture cycles (fast-sequential)
set_atpg -capture_cycles 10
set_patterns -external b14_pattern_pscan.v
run_simulation
run_fault_sim
report_summaries
exit
