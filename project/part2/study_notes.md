# ECE 553 Project Part 2: Partial Scan for b14 (study notes)

Reference notes for the Part 2 work: what was done, why, and what to say if asked.
Results and the final design are filled in at the end once the sweep is done.

---

## 1. The big picture

**Full scan (Part 1).** Every flip-flop becomes a scan flop (a flop with a 2:1 mux
on its D input). In test mode (`test_se = 1`) all flops form one shift register, so
the tester can *load* any state and *unload* (observe) every flop. The sequential
circuit turns into a purely combinational ATPG problem: inputs = PIs + flop
outputs, outputs = POs + flop D inputs. That is why Part 1 reached ~99.9% test
coverage (TC). The cost: 215 bigger flops, a scan-enable net with 215 loads (and
its buffer tree), and a long chain to shift through.

**Partial scan (Part 2).** Only K of the 215 flops are scan flops. The other
215 − K are ordinary flops. That saves area, but those plain flops can no longer
be set or observed directly, so some faults become hard or impossible to test.

**The trade-off is graded with one number:**

    M = TC / ( (A / 14233) * (N / 480) )

- TC = test coverage (%) reported by TetraMax, must be ≥ 40%
- A  = "Total area" from Design Vision's `report_area` (cell area + wire-load
       interconnect area). Full scan b14: 14233.83, which is exactly K1.
- N  = number of patterns reported by TetraMax. Full scan: ~480, which is K2.

Full scan scores M ≈ 100. Things that matter:

- **Area barely moves.** A scan flop (SDFFARX1_LVT) is 9.15 area units, a plain one
  (DFFARX1_LVT) is 7.12. Unscanning *every* flop saves ~440 cell units plus some
  wiring, i.e. a few percent of 14233. So A/K1 stays ≈ 0.95–1.0.
- **N is the big lever.** It sits in the denominator next to a 480. Halving N
  doubles M.
- **TC is capped at 100** and floored at 40.
- So in practice **M ≈ TC × 480 / N**. You win by detecting a lot of faults
  with very few patterns.

## 2. The S-graph (how the flops depend on each other)

The S-graph has one node per flop and an edge u → v when flop u's output can
reach flop v's D input through combinational logic only (no other flop in
between). It is the "skeleton" of the sequential behavior.

**How we extracted it** (`sgraph_extract.tcl`, Design Vision):
synthesize exactly as the partial-scan flow does (`compile -scan`, `change_names`),
then for every flop ask DC `all_fanin -to <ff>/D -startpoints_only -only_cells -flat`
and keep the sequential cells. Timing startpoints in the fan-in cone of a D pin are
exactly the launching flops (and input ports), so this gives the edges directly,
with no netlist parsing.

**What b14's S-graph looks like:**
- 215 flops, 16,751 flop-to-flop edges. Very dense: this is a processor, and
  the ALU connects almost everything to everything.
- 213 of 215 flops have a **self-loop**: the flop feeds its own D input, because
  almost every register holds its value unless enabled (a hold mux).
- 160 flops lie on loops, in 2 strongly connected components (SCCs = groups of
  flops that can all reach each other); the largest has 128 flops.
- Register groups (bits): reg0–reg3 (register file, 125), IR (instruction register, 32),
  addr (20), datao (32), state (1), B (1), d (2), rd (1), wr (1).
- `state` feeds 214 of the other flops and each IR bit feeds ~199 on average:
  they steer everything. The register file bits feed ~72–87. The output registers
  (addr, datao, rd, wr) feed **no** other flop. They only drive output pins.

## 3. Choosing which flops to scan

### Method A: cycle breaking (classic S-graph partial scan)
Theory (Cheng & Agrawal; Lee & Reddy, 1990): sequential ATPG is hard because of
*loops*. A loop means ATPG must reason over many clock cycles to justify a value.
If you scan enough flops to cut every loop (a **feedback vertex set**, FVS), the
rest is a pipeline of bounded depth. Self-loops are usually left unscanned because
ATPG handles them cheaply.

`rank_ffs.py` does it greedily:
1. Trim flops that can't be on a loop (no in-edge or no out-edge left).
2. Find SCCs; scan the flop with the largest in-degree × out-degree inside its
   SCC (it sits on the most loops); delete it; repeat until no loops are left.
3. Minimality pass: un-scan any chosen flop that isn't actually needed.

For b14 the FVS is **112 flops**, almost all register-file bits (reg1, reg2, reg3
fully, 17 of reg0) plus B and one IR bit. Ranking = the FVS in pick order, then the rest.

### Method B: fan-out first (controllability-driven)
The first experiment (FVS, K = 112, basic-scan ATPG) gave **TC = 4%**. Basic-scan
ATPG treats every plain flop as an unknown value X. The FVS left `state` and the IR
unscanned, and those flops control every mux and enable in the datapath. With
them at X, nothing can be sensitized, so ~27,000 faults were "ATPG untestable."

That motivates ranking by **out-degree in the S-graph**: scan first the flops
that feed the most other flops (state, then IR, then register-file bits; output
registers last). This is the structural cousin of a SCOAP controllability
measure: a flop with a huge fan-out cone is the one whose X hurts the most.

## 4. Basic-scan vs fast-sequential ATPG (`set_atpg -capture_cycles`)

- **Basic-scan ATPG** (capture_cycles 0): one load → one capture clock → unload.
  Plain flops are X (and they get scrambled during shift: DRC rule S19
  "nonscan cell disturb" fires once per plain flop. That's expected).
- **Fast-sequential ATPG** (capture_cycles d, 2..10): after loading the chain,
  TetraMax may apply up to d capture clocks. Plain flops can be initialized by the
  reset pin or loaded from scan flops in an earlier cycle, and a value captured
  into a plain output register shows up on a primary output one cycle later. That
  is how values "travel through" the plain flops. It costs ATPG time and the
  patterns compact less well (each one detects fewer faults).
- TetraMax's DRC reports the fast-sequential depth it needs; for the K = 112 design,
  `control=3, observe=1, detect=3`, so capture_cycles ≥ 4 covers it.

Example (FVS ranking, K = 112): basic-scan TC 4.2% / N 2; fast-seq depth 4
TC 77.4% / N 227 → M ≈ 168.

## 5. The coverage curve and the "pattern cap" question

TetraMax prints coverage as patterns accumulate. The first patterns do most of
the work (K = 112, depth 4): 27 patterns → 40.7%, 33 → 51.4%, 42 → 55.0%,
227 → 77.4%. Because M ≈ TC/N, stopping ATPG early (`set_atpg -patterns n`) would
raise M a lot (≈ 770 at ~30 patterns vs 168 run to completion). Whether that is
in the spirit of the assignment is a judgment call (see the final section).

---

## 6. What the exploration found (57 design points + 15 ATPG-tuning runs)

All numbers are in `results.csv` (columns: rank, K, CC, TC, A, N, M, #scan, #plain).

| Design | TC % | A | N | M | Note |
|---|---|---|---|---|---|
| Full scan (K = 215) | 99.80 | 14233.83 | 479 | 100.0 | reference |
| FVS K = 112, basic scan | 4.23 | 13887.16 | 2 | (1040) | **invalid**, TC < 40% |
| FVS K = 161, basic scan | 87.03 | 14051.57 | 469 | 90.2 | only output regs unscanned |
| FVS K = 112, CC 4 | 77.39 | 13887.16 | 227 | 167.7 | best cycle-breaking point |
| Fan-out K = 33, CC 4 | 51.10 | 13622.10 | 176 | 145.6 | state + all IR scanned |
| Fan-out K = 8, CC 8 | 66.85 | 13542.37 | 152 | 221.9 | |
| Fan-out K = 2, CC 10 | 68.24 | 13526.92 | 144 | 239.3 | |
| reg0_reg_0 only, CC 10 | 78.07 | 13524.37 | 179 | 220.3 | best non-state single flop |
| state_reg only, CC 10, abort 100 | 63.76 | 13524.49 | 115 | 280.1 | |
| **state_reg only, CC 10, abort 1000** | **73.26** | **13524.49** | **125** | **296.1** | **submitted** |

Patterns that came out of it:
- **Every extra scan flop raised TC but raised N faster.** M fell almost monotonically
  as K grew. More controllable state → more faults become testable → ATPG needs more
  patterns to hit them all, and those extra faults are the "expensive" ones.
- **Capture depth matters a lot.** TetraMax's DRC said `control=3`, so CC ≤ 2 was
  useless (TC ≤ 6%). CC 4 works; CC 10 (TetraMax's max; 12 is rejected) was best because
  each pattern runs the processor longer and detects more faults per pattern.
- **Single-flop choice:** state_reg 280 vs. 177–220 for B, d, IR[31], rd, wr, addr[0],
  datao[0], reg0[0]. `state` is the FETCH/EXECUTE phase bit. Controlling it lets ATPG
  pick which phase the processor is in at the start of each pattern.
- **ATPG knobs (K = 1):** `-optimize_patterns` is basic-scan only (TC 0.1% here), so use
  `-auto_compression`. Abort 1000 beat 10/100/300/3000. Fill adjacent ≈ random > 0.
  Results drift ±5% between runs in the same TetraMax session (`reset_state` doesn't
  fully reset); the final numbers come from a fresh run of the submitted scripts.
- **Verification:** `verify_pscan.tcl` re-reads `b14_pattern_pscan.v` and fault-simulates
  it from scratch: 125 patterns, 0 failing patterns, TC 73.73% (fault sim credits a few
  more faults than ATPG did).

## 7. The pattern-cap question (decide before submitting)

Inside one ATPG run, coverage climbs fast and then flattens (K = 1, CC 10, abort 1000):

| stop after N patterns | 10 | 16 | 20 | 30 | 40 | 60 | 125 (full) |
|---|---|---|---|---|---|---|---|
| TC % | 30.9 | 40.6 | 41.7 | 51.5 | 59.2 | 67.6 | 73.3 |
| M | (invalid) | 1280 | 1053 | 868 | 747 | 569 | 296 |

`set_atpg -patterns n` would stop ATPG at n patterns. That is within the letter of the
spec (only TC ≥ 40% is required), but it makes the flop selection almost irrelevant and
could read as gaming the metric. The submitted version runs ATPG to completion
(M = 296) and mentions the truncation result in the report.

## 8. How to reproduce (CAE)

    module load synopsys/suite
    cd ~/ece553/Project/part2            # has b14.vhd + .synopsys_dc.setup
    synopsys-run design_vision -no_gui -f sgraph_extract.tcl   # -> sgraph.txt
    python3 rank_ffs.py                                        # -> ranking_fvs.txt, ranking_fanout.txt
    RANK=fanout CCS="4 6 8 10" ./explore_k.sh 1 2 4 8 16       # -> runs/, results.csv
    cd final                                                   # the submitted design
    synopsys-run design_vision -no_gui -f synthesis_pscan.tcl  # ~1 min
    synopsys-run tmax -shell tmax_pscan.tcl                    # ~1.5 min
    synopsys-run tmax -shell verify_pscan.tcl < /dev/null

Gotchas hit along the way:
- Every terminal needs `module load synopsys/suite`, or `synopsys-run` can't find
  the tools and every run fails instantly.
- If a Tcl command errors inside `tmax -shell script.tcl`, TetraMax stops the script and
  waits at its prompt, eating whatever you type next. Feed `< /dev/null` to batch runs.
- With the module loaded, `gzip` on the PATH is a broken Synopsys wrapper; use `/usr/bin/gzip`.
- `insert_dft` does convert excluded test-ready flops back to plain DFFARX1. Check with
  `grep -oE '^ *S?DFF\w*' b14_pscan.vg | sort | uniq -c`.

## 9. Questions the instructor might ask (with answers)

- **Why only one scan flop? Isn't that barely "partial scan"?** The metric rewards
  few patterns. Each added scan flop made more faults testable, but pattern count grew
  faster than coverage, so M dropped. With fast-sequential ATPG, one well-chosen control flop
  already gives 73% TC.
- **Why didn't the textbook S-graph cycle-breaking win?** It optimizes for sequential
  ATPG *depth*, and it picked the register file (where the loops are). The real
  bottleneck here was *controllability of the control path* (state, IR). Left
  unscanned, they are X and block every datapath mux. Cycle-breaking K = 112 still beat
  full scan (M 168) once fast-sequential ATPG was on.
- **What is fast-sequential ATPG?** Load the scan chain, then pulse the capture clock up
  to d times before unloading, so ATPG reasons over d time frames. Plain flops get
  values from earlier frames (or from reset), and outputs are observed each frame.
- **Why is TC only 73%?** About 27% of the faults would need deeper sequences, or values in
  plain flops that ATPG can't set within 10 frames. That's the trade we chose: TC 73%
  instead of 99.8%, but 125 patterns instead of 479.
- **Where does the area saving come from?** Each SDFFARX1 → DFFARX1 swap saves 2.03
  cell units, plus the scan-enable buffer tree and chain wiring (interconnect area).
  214 flops → 14233.8 to 13524.5 (−5%).
- **How was the S-graph built?** `all_fanin -to <ff>/D -startpoints_only -only_cells`
  per flop in Design Vision, keeping sequential cells. Then Tarjan SCCs + greedy
  in×out-degree removal in Python.
- **What's SCOAP and how does it relate?** SCOAP gives each net a 0-/1-controllability
  and an observability number (higher = harder). The fan-out ranking is a structural
  stand-in: a flop that feeds almost every other flop has a huge impact on
  controllability when it is X.

## 10. Takeaways for future digital design

- Measure the metric's sensitivity first. Here one factor (N) dominated, and that
  changed the whole strategy.
- Control-path flops (FSM state, instruction/opcode registers) are the highest-value
  DFT targets. Datapath registers can often stay non-scan if the control path is testable.
- Fast-sequential ATPG makes partial scan practical; know your tool's depth limits.
- Automate the sweep (one script, one CSV), verify the final patterns independently,
  and regenerate final deliverables from a clean run of the exact submitted scripts.
