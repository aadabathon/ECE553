# synthesis_pscan.tcl -- ECE553 F26 Project Part 2: partial-scan synthesis of b14
# Run from a folder holding b14.vhd and .synopsys_dc.setup (takes ~1 minute):
#   synopsys-run design_vision -no_gui -f synthesis_pscan.tcl | tee synth_pscan.log
# Writes b14_pscan.vg, b14_pscan.stil and reports/ (area, scan chain, DRC).
# By default this builds the submitted design: ONLY state_reg is a scan flop;
# the other 214 flops stay plain (non-scan) D flip-flops.
# For design exploration, explore_k.sh drops a scan_ffs.txt (one netlist flop
# name per line, e.g. IR_reg_3_) in the run folder, and that list is used instead.
file mkdir reports

# Read RTL, add dedicated scan-in / scan-enable / scan-out ports (as in Part 1)
read_file -format vhdl b14.vhd
current_design b14
link
create_port -direction in  {test_si test_se}
create_port -direction out {test_so}

# Test-ready compile maps every flop to a mux-D scan flop for now;
# change_names gives the final netlist names that scan_ffs.txt uses
set_scan_configuration -style multiplexed_flip_flop
compile -scan
change_names -hierarchy -rule verilog

# Partial scan: every flop NOT in the scan list is excluded from scan.
# insert_dft then converts those test-ready flops back to plain flops.
set scan_list {state_reg}
if {[file exists scan_ffs.txt]} {
  set fh [open scan_ffs.txt r]
  set scan_list [split [string trim [read $fh]] "\n"]
  close $fh
}
set scan_ffs {}
if {[llength $scan_list] > 0} { set scan_ffs [get_cells $scan_list] }
set nonscan [remove_from_collection [all_registers] $scan_ffs]
puts "PSCAN scan=[sizeof_collection $scan_ffs] nonscan=[sizeof_collection $nonscan]"
if {[sizeof_collection $nonscan] > 0} { set_scan_element false $nonscan }

# Test protocol: clock = clock (rising edge), reset = async, ACTIVE HIGH
set test_default_period 100
set_dft_signal -view existing_dft -type ScanClock -timing {45 55} -port clock
set_dft_signal -view existing_dft -type Reset -active_state 1 -port reset
set_dft_signal -view spec -type ScanDataIn  -port test_si
set_dft_signal -view spec -type ScanDataOut -port test_so
set_dft_signal -view spec -type ScanEnable  -port test_se -active_state 1
create_test_protocol

# One scan chain through the selected flops only
set_scan_configuration -chain_count 1 -clock_mixing no_mix
set_scan_path chain1 -scan_data_in test_si -scan_data_out test_so
dft_drc
preview_dft
insert_dft
set_scan_state scan_existing
redirect -tee reports/dft_drc_pscan.rpt {dft_drc -coverage_estimate}

# Reports (A for the metric = "Total area" in area_pscan.rpt)
redirect -tee reports/area_pscan.rpt {report_area}
report_scan_path -view existing_dft -chain all > reports/chain_pscan.rpt
report_reference > reports/ref_pscan.rpt

# Outputs for TetraMax
change_names -hierarchy -rule verilog
write -format verilog -hierarchy -output b14_pscan.vg
set test_stil_netlist_format verilog
write_test_protocol -output b14_pscan.stil
exit
