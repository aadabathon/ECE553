# tune2.tcl -- second ATPG option sweep on the K=1 netlist (abort limit x capture depth)
read_netlist b14_pscan.vg
read_netlist /srv/auto/apps/saed32_edk/2023/lib/stdcell_lvt/verilog/saed32nm_lvt.v -library
run_build_model b14
set_drc b14_pscan.stil
run_drc
set_faults -model stuck
add_faults -all
source ../../../explore/exp.tcl
set b "-merge high -fill adjacent -capture_cycles"
exp cc10_a1000_ac "-abort_limit 1000 $b 10" "-auto_compression"
exp cc9_a1000_ac  "-abort_limit 1000 $b 9" "-auto_compression"
exp cc8_a1000_ac  "-abort_limit 1000 $b 8" "-auto_compression"
exp cc10_a300_ac  "-abort_limit 300 $b 10" "-auto_compression"
exp cc10_a3000_ac "-abort_limit 3000 $b 10" "-auto_compression"
exit
