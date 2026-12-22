"""Shared chart style for the static figures."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
INK, INK2, GRID, BLUE, ORANGE, RED, GREY = "#191919", "#666666", "#e7e7e7", "#257de0", "#f47230", "#dc3c3d", "#aab1bb"
have = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams.update({"font.family": [f for f in ("Inter", "Arial", "Helvetica", "DejaVu Sans") if f in have], "font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c2c2c2", "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
def figure(title, sub, h=4.2, w=10, **k):
    fig, ax = plt.subplots(figsize=(w, h), **k); fig.text(.012, 1 - .14 / h, title, fontsize=15, fontweight="bold", va="top"); fig.text(.012, 1 - .45 / h, sub, fontsize=11, color=INK2, va="top"); fig.subplots_adjust(top=1 - .95 / h, bottom=.62 / h, left=.07, right=.98); return fig, ax
def clean(ax, axis="y"): ax.grid(axis=axis, color=GRID, lw=1); ax.set_axisbelow(True); ax.tick_params(length=0); ax.spines["left" if axis == "y" else "bottom"].set_visible(False)
def hbar(ax, names, vals, labels, colors, pad=.01):
    y = list(range(len(names))); ax.barh(y, vals, height=.5, color=colors); ax.invert_yaxis(); ax.set_yticks(y, names, color=INK, fontsize=11.5); clean(ax, "x"); ax.spines["left"].set_visible(True); m = max(abs(v) for v in vals)
    for i, (v, l) in enumerate(zip(vals, labels)): ax.text(v + m * pad * (1 if v >= 0 else -1), i, l, va="center", ha="left" if v >= 0 else "right", fontweight="bold")
def save(fig, path): path.parent.mkdir(exist_ok=True); fig.savefig(path, dpi=160); plt.close(fig)
