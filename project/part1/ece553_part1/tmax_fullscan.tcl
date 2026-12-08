# tmax_fullscan.tcl -- ECE553 F26 Project Part 1: full-scan stuck-at ATPG for b14
# Run from the same folder, after synthesis_fullscan.tcl:
#   tmax -shell tmax_fullscan.tcl | tee tmax_fullscan.log

# Netlist + SAED32 LVT cell models (same lib DC mapped to)
read_netlist b14_fullscan.vg
read_netlist /srv/auto/apps/saed32_edk/2023/lib/stdcell_lvt/verilog/saed32nm_lvt.v -library
run_build_model b14

# Scan DRC using the test protocol written by DFT Compiler
set_drc b14_fullscan.stil
run_drc

# Fault list: all stuck-at faults
set_faults -model stuck
add_faults -all

# ATPG settings
#  abort_limit 1000 : spend more backtracks before giving up (abort 10 left 255 faults aborted)
#  merge high       : dynamic compaction, merge many faults into each pattern
#  fill adjacent    : fill don't-care scan bits with adjacent values (fortuitous detection, fewer patterns)
set_atpg -abort_limit 1000 -merge high -fill adjacent

# Pass 1: pattern-count-optimized ATPG
run_atpg -optimize_patterns
report_summaries

# Pass 2: top-off ATPG with compression for any faults pass 1 left undetected
run_atpg -auto_compression

# Pass 3: plain ATPG at abort_limit 1000 for the few faults auto_compression aborted
run_atpg

# Reports
set_faults -summary verbose
set_faults -report uncollapsed
report_summaries

# Final patterns, binary format
write_patterns b14_pattern_fullscan.v -format binary -replace
exit
