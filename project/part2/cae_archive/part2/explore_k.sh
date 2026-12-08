#!/bin/bash
# explore_k.sh -- ECE553 F26 Project Part 2: design-space exploration over K
# For each K: scan the top-K flops of ranking_$RANK.txt, synthesize, run ATPG for
# each capture-cycle setting in $CCS, and append TC, A, N, M to results.csv.
# Usage (from part2/, after `module load synopsys/suite`):
#   RANK=fanout CCS="0 2 4" ./explore_k.sh 20 40 60 80
# RANK = fvs (S-graph cycle breaking, default) or fanout (most fan-out first);
#        any ranking_<name>.txt works (one_<flop> files tested single flops).
# ABORT = ATPG abort limit for the sweep (default 100, keeps each run short).
# Each design point lives in runs/<RANK>_kNNN/ (re-running skips synthesis if done).
set -u
CCS=${CCS:-0}
RANK=${RANK:-fvs}
ABORT=${ABORT:-100}
[ -f results.csv ] || echo "rank,K,CC,TC,A,N,M,scan_ffs,plain_ffs,atpg_s" > results.csv
for K in "$@"; do
  d=runs/${RANK}_k$(printf %03d "$K")
  mkdir -p "$d" && cd "$d" || exit 1
  ln -sf ../../b14.vhd ../../.synopsys_dc.setup ../../synthesis_pscan.tcl ../../tmax_pscan.tcl .
  head -n "$K" "../../ranking_$RANK.txt" > scan_ffs.txt
  [ -f b14_pscan.vg ] || synopsys-run design_vision -no_gui -f synthesis_pscan.tcl < /dev/null > synth.log 2>&1
  A=$(awk '/Total area:/{a=$3} END{print a}' reports/area_pscan.rpt)
  nscan=$(grep -c 'SDFF' b14_pscan.vg)
  nplain=$(grep -cE '^ *DFF' b14_pscan.vg)
  for CC in $CCS; do
    t0=$SECONDS
    CC=$CC ABORT=$ABORT synopsys-run tmax -shell tmax_pscan.tcl < /dev/null > "tmax_cc$CC.log" 2>&1
    mv -f b14_pattern_pscan.v "pat_cc$CC.v" 2>/dev/null
    TC=$(awk '/test coverage/{v=$3} END{sub("%","",v); print v}' "tmax_cc$CC.log")
    N=$(awk '/#internal patterns/{v=$NF} END{print v}' "tmax_cc$CC.log")
    M=$(awk -v tc="$TC" -v a="$A" -v n="$N" 'BEGIN{if (n>0 && a>0) printf "%.1f", tc/((a/14233)*(n/480)); else print "NA"}')
    echo "$RANK,$K,$CC,$TC,$A,$N,$M,$nscan,$nplain,$((SECONDS-t0))" | tee -a ../../results.csv
  done
  cd ../..
done
