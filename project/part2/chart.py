"""M vs K chart for the ECE553 Part 2 report (static PNG for Word)."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

TEXT, TEXT2, GRID = '#191919', '#666666', '#e6e6e6'
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'

series = [
    ('Fan-out ranking, 10 capture cycles', BLUE, 'o',
     [1, 2, 4, 8, 16], [280.1, 239.3, 222.1, 211.7, 204.4]),
    ('Fan-out ranking, 4 capture cycles', ORANGE, 's',
     [1, 2, 4, 8, 16, 33, 50, 70, 112, 161, 215],
     [208.6, 149.0, 156.4, 148.6, 137.4, 145.6, 80.6, 72.3, 85.5, 87.8, 100.1]),
    ('Cycle-breaking (FVS) ranking, 4 capture cycles', AQUA, '^',
     [60, 112, 140, 161, 215], [139.8, 167.7, 147.1, 87.8, 100.1]),
]

plt.rcParams.update({'font.family': 'Calibri', 'font.size': 8.5})
fig, ax = plt.subplots(figsize=(6.9, 2.55), dpi=220)
for name, col, mk, k, m in series:
    ax.plot(k, m, color=col, lw=1.6, marker=mk, ms=4.5, mec='white', mew=0.8, label=name, zorder=3)

ax.axhline(100, color=TEXT2, lw=1, ls=(0, (4, 3)), zorder=2)
ax.text(0.95, 92, 'full scan (M = 100)', color=TEXT2, ha='left', va='top', fontsize=8)

# submitted design (same K=1 netlist, tuned ATPG: abort 1000)
ax.plot([1], [296.1], marker='*', ms=11, color=BLUE, mec=TEXT, mew=0.6, zorder=4)
ax.annotate('submitted: only state_reg scanned,\n10 capture cycles, abort 1000 (M = 296)',
            xy=(1, 296.1), xytext=(1.35, 292), color=TEXT, fontsize=8, va='center')

# direct labels at line ends (relief for the low-contrast hues)
ax.text(17.5, 204.4, '10 cycles', color=TEXT, fontsize=8, va='center')
ax.text(47, 185, 'FVS, 4 cycles', color=TEXT, fontsize=8, va='center')
ax.text(19, 122, 'fan-out, 4 cycles', color=TEXT, fontsize=8, va='center')

ax.set_xscale('log')
ticks = [1, 2, 4, 8, 16, 33, 60, 112, 215]
ax.set_xticks(ticks)
ax.set_xticklabels([str(t) for t in ticks])
ax.minorticks_off()
ax.set_xlim(0.85, 300)
ax.set_ylim(0, 330)
ax.set_xlabel('K = number of scan flip-flops (log scale)', color=TEXT)
ax.set_ylabel('M', color=TEXT)
ax.grid(axis='y', color=GRID, lw=0.8)
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
for s in ('left', 'bottom'):
    ax.spines[s].set_color('#bdbdbd')
ax.tick_params(colors=TEXT2, length=3)
leg = ax.legend(loc='upper right', frameon=False, fontsize=7.8, handlelength=2.2)
for t in leg.get_texts():
    t.set_color(TEXT)
fig.tight_layout(pad=0.3)
fig.savefig('m_vs_k.png')
print('ok')
