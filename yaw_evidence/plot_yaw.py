"""Plot the two positive G1 traces from the replay CSV (no robot telemetry)."""

import csv
import sys
import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
import numpy as np

csv_file, png_file = sys.argv[1:]
with open(csv_file, newline="", encoding="utf8") as f:
    rows = [r for r in csv.DictReader(f) if r["model"] == "g1"]

ink, muted, line = "#172c41", "#506679", "#dce4ed"
control, desired, light, base = "#006a7c", "#b74a08", "#d6edef", "#7a8493"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10.5,
        "text.color": ink,
        "axes.unicode_minus": True,
    }
)
fig = plt.figure(figsize=(13, 7.45), dpi=130, facecolor="white")


def label(x, y, s, size=11, weight="normal", color=ink, **kw):
    fig.text(x, y, s, fontsize=size, weight=weight, color=color, **kw)


def axis(x, y, w, h, xmax, ticks, limits, marks, fmt):
    a = fig.add_axes((x, y, w, h))
    a.set_facecolor("#f7f9fb")
    for spine in a.spines.values():
        spine.set_visible(False)
    a.set_xlim(0, xmax)
    a.set_xticks(ticks)
    a.set_ylim(*limits)
    a.set_yticks(marks)
    a.tick_params(colors=muted, length=0, pad=5, labelsize=9)
    a.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: fmt(x)))
    a.grid(True, color=line, lw=0.7)
    a.set_axisbelow(True)
    return a


label(0.046, 0.935, "G1  /  Gentle turns below the 0.30 rad/s minimum", 19.5, "bold")
label(
    0.046,
    0.885,
    "12 s of commands    /    12 Hz timer    /    10 plans per second on average    /    0.5 m/s input",
    11.5,
    "normal",
    muted,
)
for x, c, t, dash in (
    (0.071, control, "Low-yaw MPC", "-"),
    (0.279, desired, "Requested rate", "--"),
    (0.501, base, "Default output", "-"),
):
    fig.add_artist(
        Line2D(
            [x, x + 0.038],
            [0.830, 0.830],
            color=c,
            linewidth=2.5,
            linestyle=dash,
            transform=fig.transFigure,
        )
    )
    label(x + 0.048, 0.822, t, 10.5, "bold", ink)
for col, idx in enumerate((1, 2)):
    x = 0.073 + 0.485 * col
    rate = 0.75 * idx / 7
    src = [r for r in rows if abs(float(r["rate"]) - rate) < 1e-9]
    assert len(src) == 144
    u = np.array([float(r["mpc_yaw"]) for r in src])
    baseline = np.array([float(r["base_yaw"]) for r in src])
    times = np.arange(145) / 12.0
    held = np.r_[u, u[-1]]
    residual = np.r_[0, np.cumsum((u - rate) / 12)]
    switches = int(np.count_nonzero(np.diff(np.r_[0, u])))
    label(x, 0.744, f"{rate:.4f} rad/s", 16, "bold")
    label(
        x + 0.406,
        0.746,
        f"{switches} switches in 12 s",
        10.5,
        "normal",
        muted,
        ha="right",
    )
    label(x, 0.685, "Yaw command (rad/s), first 6 s", 10.6, "bold", ink)
    a = axis(
        x,
        0.505,
        0.406,
        0.157,
        6,
        list(range(7)),
        (-0.026, 0.33),
        [0, 0.15, 0.3],
        lambda n: f"{n:.2f}",
    )
    a.step(times, held, where="post", lw=2.1, color=control, zorder=5)
    a.fill_between(times, 0, held, step="post", color=light, zorder=1)
    a.axhline(rate, ls=(0, (4, 2)), color=desired, lw=2, zorder=6)
    a.axhline(0, color=base, lw=2, zorder=4)
    a.text(1.02, -0.125, "s", transform=a.transAxes, fontsize=9, color=muted)
    label(x, 0.410, "Heading error with MPC (rad), all 12 s", 10.6, "bold")
    b = axis(
        x,
        0.226,
        0.406,
        0.158,
        12,
        [0, 2, 4, 6, 8, 10, 12],
        (-0.062, 0.062),
        [-0.06, 0, 0.06],
        lambda n: f"{n:.2f}".replace("-", chr(8722)),
    )
    b.axhline(0, lw=1, color=muted)
    b.fill_between(times, residual, 0, color=light)
    b.plot(times, residual, color=control, lw=1.8)
    b.text(1.02, -0.125, "s", transform=b.transAxes, fontsize=9, color=muted)
    label(x, 0.128, "Peak absolute error", 10.4, "normal", muted)
    label(x + 0.136, 0.128, f"{max(abs(residual)):.4f} rad", 11, "bold", control)
    label(x + 0.235, 0.128, f"(default  {rate * 12:.4f} rad)", 10.4, "normal", muted)
fig.add_artist(
    Rectangle((0.045, 0.087), 0.916, 0.0017, facecolor=line, transform=fig.transFigure)
)
label(
    0.046,
    0.043,
    "Heading error integrates the held command minus the requested rate. This replay measures command output only.",
    10.3,
    "normal",
    muted,
)
fig.savefig(png_file, dpi=130, metadata={"Software": "Matplotlib"})
