# Partial-Scan ATPG for ITC’99 b14

An ECE 553 design-for-test project on the b14 benchmark. The final design puts one flip-flop, `state_reg`, on a scan chain and leaves the other 214 unscanned. Synopsys TetraMax applies up to ten functional capture cycles after each scan load.

| Scan flip-flops | Stuck-at test coverage | Synthesized area | Test patterns | Objective score |
| ---: | ---: | ---: | ---: | ---: |
| 1 of 215 | 73.26% | 13,524.49 | 125 | **296.1** |

## How the design was selected

1. Extract the flip-flop dependency graph from Design Vision and rank candidates by cycle breaking and by fan-out.
2. Sweep the number of scan flip-flops and the ATPG capture depth. The [sweep data](results.csv) contains 57 configurations, 45 of which reached the 40% coverage threshold.
3. Tune the strongest candidate, a one-flop scan chain through `state_reg`, with a higher ATPG abort limit and automatic compression. The best eligible sweep run scored 280.1. The tuned run scored 296.1.

The score divides test coverage by normalized area and pattern count:

```text
M = TC / ((area / 14233) × (patterns / 480))
```

The full-scan reference score is approximately 100. In this sweep, pattern count changed much more than area, so choosing a control flip-flop that could support short test sets mattered most to the score. See the [project report](shebani.docx) for the selection method and comparison table.

## Reproduce the final run

Run these commands in this directory on UW CAE Linux. You need the b14 RTL (`b14.vhd`), the course `.synopsys_dc.setup`, Synopsys Design Vision and TetraMax, and access to the SAED32 LVT cell models. The default synthesis configuration applies when `scan_ffs.txt` is absent.

```bash
module load synopsys/suite
synopsys-run design_vision -no_gui -f synthesis_pscan.tcl | tee synth_pscan.log
synopsys-run tmax -shell tmax_pscan.tcl | tee tmax_pscan.log
synopsys-run tmax -shell verify_pscan.tcl < /dev/null | tee verify_pscan.log
```

The verification step reloads the saved patterns, checks for simulation mismatches, and reports coverage from fault simulation. To reproduce a subset of the exploration, run the following in a working copy. The sweep appends rows to `results.csv`.

```bash
synopsys-run design_vision -no_gui -f sgraph_extract.tcl
python3 rank_ffs.py
RANK=fanout CCS="4 6 8 10" bash explore_k.sh 1 2 4 8 16 33
```

For another Synopsys installation, use the native tool commands and configure the SAED32 model paths for that environment. See [readme.txt](readme.txt) for the original run notes.

## Project files

| File | Purpose |
| --- | --- |
| [synthesis_pscan.tcl](synthesis_pscan.tcl) | Maps b14, inserts the scan chain, and writes the netlist and test protocol. |
| [tmax_pscan.tcl](tmax_pscan.tcl) · [verify_pscan.tcl](verify_pscan.tcl) | Generate and verify the stuck-at test patterns. |
| [sgraph_extract.tcl](sgraph_extract.tcl) · [rank_ffs.py](rank_ffs.py) · [explore_k.sh](explore_k.sh) | Extract dependencies, rank scan candidates, and sweep design settings. |
| [b14_pscan.vg](b14_pscan.vg) · [b14_pscan.stil](b14_pscan.stil) | Final gate-level netlist and scan test protocol. |
| [b14_pattern_pscan.v](b14_pattern_pscan.v) | Final TetraMax test patterns in binary format. |
| [results.csv](results.csv) · [shebani.docx](shebani.docx) | Design-space measurements and project report. |
