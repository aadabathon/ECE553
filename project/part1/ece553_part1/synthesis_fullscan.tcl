# synthesis_fullscan.tcl -- ECE553 F26 Project Part 1: full-scan synthesis of b14
# Run from the folder holding b14.vhd and .synopsys_dc.setup:
#   design_vision -no_gui -f synthesis_fullscan.tcl | tee synth_fullscan.log
file mkdir reports

# Read RTL
read_file -format vhdl b14.vhd
current_design b14
link

# b14 has no test ports, so add dedicated scan-in / scan-enable / scan-out
create_port -direction in  {test_si test_se}
create_port -direction out {test_so}

# Map every flop to a mux-D scan flop
set_scan_configuration -style multiplexed_flip_flop
compile -scan

# Test protocol: clock = clock (rising edge), reset = async, ACTIVE HIGH
set test_default_period 100
set_dft_signal -view existing_dft -type ScanClock -timing {45 55} -port clock
set_dft_signal -view existing_dft -type Reset -active_state 1 -port reset
set_dft_signal -view spec -type ScanDataIn  -port test_si
set_dft_signal -view spec -type ScanDataOut -port test_so
set_dft_signal -view spec -type ScanEnable  -port test_se -active_state 1
create_test_protocol

# Full scan: one chain through all flops
set_scan_configuration -chain_count 1 -clock_mixing no_mix
set_scan_path chain1 -scan_data_in test_si -scan_data_out test_so
dft_drc
preview_dft
insert_dft
set_scan_state scan_existing
redirect -tee reports/dft_drc_fullscan.rpt {dft_drc -coverage_estimate}

# Reports
redirect -tee reports/area_fullscan.rpt {report_area}
report_scan_path -view existing_dft -chain all > reports/chain_fullscan.rpt
report_scan_path -view existing_dft -cell all  > reports/cell_fullscan.rpt

# Outputs for TetraMax
change_names -hierarchy -rule verilog
write -format verilog -hierarchy -output b14_fullscan.vg
write -format ddc -hierarchy -output b14_fullscan.ddc
set test_stil_netlist_format verilog
write_test_protocol -output b14_fullscan.stil
exit
