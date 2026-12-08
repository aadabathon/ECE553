# tmax_pscan.tcl -- ECE553 F26 Project Part 2: stuck-at ATPG for partial-scan b14
# Run from the same folder, after synthesis_pscan.tcl (takes ~1-2 minutes):
#   synopsys-run tmax -shell tmax_pscan.tcl | tee tmax_pscan.log
# Writes b14_pattern_pscan.v (binary patterns) and prints the fault/pattern summary.
#
# Only state_reg is scanned, so basic-scan ATPG alone finds almost nothing: the
# other 214 flops are unknown (X) at the start of every pattern. Fast-sequential
# ATPG fixes that: each pattern loads the scan chain, then applies up to CC
# capture clocks, so the circuit runs a few cycles from known inputs, plain flops
# pick up known values, and captured values reach the primary outputs.
#
# Optional env vars (explore_k.sh sets them for the design-space sweep):
#   CC    = max capture cycles for fast-sequential ATPG (default 10, the maximum)
#   ABORT = abort limit (default 1000; the K sweep used 100 to keep runs short)

# Netlist + SAED32 LVT cell models
read_netlist b14_pscan.vg
read_netlist /srv/auto/apps/saed32_edk/2023/lib/stdcell_lvt/verilog/saed32nm_lvt.v -library
run_build_model b14

# Scan DRC using the test protocol written by DFT Compiler.
# Expect S19 (nonscan cell disturb) once per plain flop: they also get clocked
# while the chain shifts, so they hold garbage until ATPG re-initializes them.
set_drc b14_pscan.stil
run_drc

# Fault list: all stuck-at faults
set_faults -model stuck
add_faults -all

# ATPG settings
#  capture_cycles : fast-sequential depth (0 = basic scan only)
#  abort_limit    : backtracks per fault before giving up
#  merge high + fill adjacent : same compaction recipe as Part 1
#  -auto_compression : dynamic compaction; -optimize_patterns is basic-scan only
set cc 10
if {[info exists env(CC)]} { set cc $env(CC) }
set abort 1000
if {[info exists env(ABORT)]} { set abort $env(ABORT) }
set_atpg -abort_limit $abort -merge high -fill adjacent -capture_cycles $cc
run_atpg -auto_compression

# Reports
set_faults -summary verbose
set_faults -report uncollapsed
report_summaries

# Final patterns, binary format
write_patterns b14_pattern_pscan.v -format binary -replace
exit
