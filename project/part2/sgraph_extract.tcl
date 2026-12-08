# sgraph_extract.tcl -- ECE553 F26 Project Part 2: dump the S-graph of b14
# S-graph = one node per flip-flop, edge u->v when u's output reaches v's D input
# through combinational logic only. Run from part2/ (needs b14.vhd, .synopsys_dc.setup):
#   synopsys-run design_vision -no_gui -f sgraph_extract.tcl | tee logs/sgraph.log
# Output: sgraph.txt, one line per flop:  <flop> : <flops feeding its D pin>

# Same front end as synthesis_pscan.tcl, so flop names match exactly
read_file -format vhdl b14.vhd
current_design b14
link
create_port -direction in  {test_si test_se}
create_port -direction out {test_so}
set_scan_configuration -style multiplexed_flip_flop
compile -scan
change_names -hierarchy -rule verilog

set fp [open sgraph.txt w]
foreach_in_collection ff [all_registers] {
  # D pin only (not SI/SE, which are just tied off before insert_dft)
  set d [get_pins -of_objects $ff -filter "lib_pin_name==D"]
  # timing startpoints in the fan-in cone of D = launching flops and input ports
  set src [all_fanin -to $d -startpoints_only -only_cells -flat]
  set l {}
  foreach_in_collection s [filter_collection $src "is_sequential==true"] {
    lappend l [get_object_name $s]
  }
  puts $fp "[get_object_name $ff] : $l"
}
close $fp
puts "SGRAPH flops: [sizeof_collection [all_registers]]"

# Cell areas, to explain the area savings of a non-scan flop in the report
foreach c {SDFFARX1_LVT DFFARX1_LVT} {
  puts "CELLAREA $c [get_attribute [get_lib_cells */$c] area]"
}
exit
