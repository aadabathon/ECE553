# tune.tcl -- ATPG option sweep on one partial-scan netlist (uses Part 1's exp helper)
read_netlist b14_pscan.vg
read_netlist /srv/auto/apps/saed32_edk/2023/lib/stdcell_lvt/verilog/saed32nm_lvt.v -library
run_build_model b14
set_drc b14_pscan.stil
run_drc
set_faults -model stuck
add_faults -all
source ../../../explore/exp.tcl
set b "-merge high -capture_cycles"
exp cc10_a100_ac   "-abort_limit 100 -fill adjacent $b 10" "-auto_compression"
exp cc10_a10_ac    "-abort_limit 10 -fill adjacent $b 10" "-auto_compression"
exp cc10_a1000_ac  "-abort_limit 1000 -fill adjacent $b 10" "-auto_compression"
exp cc10_a100_opt  "-abort_limit 100 -fill adjacent $b 10" "-optimize_patterns"
exp cc10_a100_pl   "-abort_limit 100 -fill adjacent $b 10" ""
exp cc10_a100_fR   "-abort_limit 100 -fill random $b 10" "-auto_compression"
exp cc10_a100_f0   "-abort_limit 100 -fill 0 $b 10" "-auto_compression"
exp cc9_a100_ac    "-abort_limit 100 -fill adjacent $b 9" "-auto_compression"
exp cc7_a100_ac    "-abort_limit 100 -fill adjacent $b 7" "-auto_compression"
exp cc12_a100_ac   "-abort_limit 100 -fill adjacent $b 12" "-auto_compression"
exit
