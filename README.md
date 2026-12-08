# ECE 553 · Testing and Testable Design of Digital Systems

This repository contains course work from ECE 553 at UW–Madison. The featured project uses partial scan to generate a compact set of stuck-at test patterns for the ITC’99 b14 benchmark.

## Featured project: Partial-scan ATPG for b14

The submitted design scans one flip-flop, `state_reg`, and leaves the other 214 unscanned. TetraMax uses up to ten capture cycles to reach **73.26% test coverage in 125 patterns**. With a synthesized area of 13,524.49, this gives an objective score of **296.1**.

The design sweep compared cycle breaking and fan-out rankings across different scan chain sizes and capture depths. The best candidate used `state_reg`, a control flip-flop that feeds most of the design. Further ATPG tuning improved its score from 280.1 to 296.1.

- [Project overview and reproduction steps](project/part2/ece553_final_project/README.md)
- [Original run instructions](project/part2/ece553_final_project/readme.txt)
- [Sweep results](project/part2/ece553_final_project/results.csv) and [project report](project/part2/ece553_final_project/shebani.docx)

The flow uses Synopsys Design Vision for synthesis and scan insertion and TetraMax for pattern generation and verification. The project directory includes the scripts, final netlist, scan protocol, and saved binary test patterns.
