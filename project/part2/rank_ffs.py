#!/usr/bin/env python3
"""rank_ffs.py -- ECE553 F26 Project Part 2: rank b14 flip-flops for partial scan.

Input : sgraph.txt (from sgraph_extract.tcl), lines "<ff> : <ffs feeding its D>"
Output: ranking_fvs.txt (cycle breaking) and ranking_fanout.txt (fan-out first),
        one flop per line, most important to scan first
Usage : python3 rank_ffs.py [sgraph.txt] [ranking_fvs.txt]

Method: S-graph cycle breaking (Cheng & Agrawal 1990; Lee & Reddy 1990).
  Sequential ATPG is hard because of feedback loops between flops: a loop
  forces ATPG to reason over many clock cycles. If every loop is cut by a
  scan flop, the rest of the circuit is a pipeline of bounded depth.
  Self-loops (a flop feeding only itself, e.g. hold muxes and counters) are
  left alone; ATPG handles them cheaply.
  1. Drop every flop that cannot be on a loop (no in-edge or no out-edge
     among the flops still in the graph). Repeat until nothing changes.
  2. Split what is left into strongly connected components (SCCs = groups of
     flops that all reach each other). Pick the flop with the largest
     in-degree x out-degree inside its SCC (it sits on the most loops), scan it,
     delete it, and go back to step 1. Stop when no loops remain.
  3. Minimality pass: put back any chosen flop that is not needed.
  The chosen flops form a feedback vertex set (FVS). Ranking = FVS flops in the
  order chosen, then the remaining flops by how much logic they touch.
"""
import sys
from collections import defaultdict

SRC = sys.argv[1] if len(sys.argv) > 1 else 'sgraph.txt'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'ranking_fvs.txt'

# ---- read the S-graph -------------------------------------------------------
pred, succ, selfloop, nodes = defaultdict(set), defaultdict(set), set(), []
for line in open(SRC):
    if ':' not in line:
        continue
    dst, srcs = line.split(':', 1)
    dst = dst.strip()
    nodes.append(dst)
    for s in srcs.split():
        if s == dst:
            selfloop.add(dst)          # self-loop: ignored for cycle breaking
        else:
            pred[dst].add(s)
            succ[s].add(dst)
nodes = sorted(set(nodes))
n_edges = sum(len(pred[n]) for n in nodes)


def sccs(alive):
    """Tarjan's algorithm (iterative) on the subgraph induced by `alive`."""
    index, low, stack, on, out, i = {}, {}, [], set(), [], 0
    for root in sorted(alive):
        if root in index:
            continue
        work = [(root, iter(sorted(succ[root] & alive)))]
        index[root] = low[root] = i; i += 1; stack.append(root); on.add(root)
        while work:
            v, it = work[-1]
            for w in it:
                if w not in index:
                    index[w] = low[w] = i; i += 1; stack.append(w); on.add(w)
                    work.append((w, iter(sorted(succ[w] & alive))))
                    break
                if w in on:
                    low[v] = min(low[v], index[w])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[v])
                if low[v] == index[v]:
                    comp = set()
                    while True:
                        w = stack.pop(); on.discard(w); comp.add(w)
                        if w == v:
                            break
                    out.append(comp)
    return out


def trim(alive):
    """Step 1: repeatedly drop flops with no in-edge or no out-edge."""
    alive = set(alive)
    changed = True
    while changed:
        changed = False
        for n in sorted(alive):
            if not (pred[n] & alive) or not (succ[n] & alive):
                alive.discard(n); changed = True
    return alive


def acyclic(alive):
    return not trim(alive)


# ---- greedy cycle breaking ---------------------------------------------------
alive, fvs = trim(nodes), []
first = [c for c in sccs(alive) if len(c) > 1]
print(f'flops {len(nodes)}, edges {n_edges} (+{len(selfloop)} self-loops)')
print(f'flops on loops: {len(alive)}, nontrivial SCCs: {len(first)}, '
      f'largest SCC: {max((len(c) for c in first), default=0)}')
while alive:
    best, key = None, None
    for comp in sccs(alive):
        if len(comp) < 2:
            continue
        for n in comp:
            k = (len(pred[n] & comp) * len(succ[n] & comp), len(pred[n] & comp) + len(succ[n] & comp), n)
            if key is None or k > key:
                best, key = n, k
    fvs.append(best)
    alive = trim(alive - {best})
greedy = len(fvs)

# Step 3: drop chosen flops that are not needed to keep the graph loop-free
for n in reversed(list(fvs)):
    rest = [m for m in fvs if m != n]
    if acyclic(set(nodes) - set(rest)):
        fvs = rest
print(f'cycle-breaking set: greedy {greedy} -> {len(fvs)} after minimality pass')
assert acyclic(set(nodes) - set(fvs))

# ---- order the remaining flops ------------------------------------------------
# Sequential depth of the loop-free remainder: longest chain of non-scan flops
# (scan flops act as pseudo inputs/outputs and cut the chain).
left = [n for n in nodes if n not in fvs]
depth = {}
def d(n, seen=()):
    if n not in depth:
        depth[n] = 1 + max((d(p) for p in pred[n] if p not in fvs and p != n), default=0)
    return depth[n]
sys.setrecursionlimit(10000)
print(f'max sequential depth with the FVS scanned: {max((d(n) for n in left), default=0)}')
# Remaining flops: most connected first (they touch the most logic), self-loop
# flops ahead of ties since they need several cycles to set to a value.
left.sort(key=lambda n: (-(len(pred[n]) + len(succ[n])), n not in selfloop, n))

ranking = fvs + left
with open(OUT, 'w') as f:
    f.write('\n'.join(ranking) + '\n')
print(f'wrote {OUT}: {len(ranking)} flops (first {len(fvs)} = cycle-breaking set)')

# ---- second ranking: fan-out first ---------------------------------------------
# Flops that feed the most other flops (state, IR, ...) steer the whole datapath:
# left unscanned they are X in basic-scan ATPG and block most faults (the
# structural analogue of a SCOAP controllability measure). Ties keep FVS order;
# flops feeding no other flop (output registers) come last.
pos = {n: i for i, n in enumerate(ranking)}
fan = sorted(nodes, key=lambda n: (-len(succ[n]), pos[n]))
with open('ranking_fanout.txt', 'w') as f:
    f.write('\n'.join(fan) + '\n')
print('wrote ranking_fanout.txt (most fan-out first):', ' '.join(fan[:5]), '...')
