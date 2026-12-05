#!/usr/bin/env python3
"""Parse an extreme-parkour (rsl_rl) text log and plot training curves.

Usage:
    python scripts/plot_curves.py
    python scripts/plot_curves.py --log path/to/train.log --out plots/run.png
"""
import argparse
import csv
import os
import re
from collections import OrderedDict

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --- palette (dataviz reference palette, light mode; slots 1-3) -------------
SURFACE = "#ffffff"
INK = "#191919"
INK2 = "#666666"
GRID = "#e7e7e7"
BASELINE = "#c2c2c2"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]

ANSI = re.compile(r"\x1b\[[0-9;]*m")
ITER = re.compile(r"Learning iteration (\d+)/")
NUM = r"[-\d.eE+]+"
PATTERNS = OrderedDict([
    ("steps_per_s", re.compile(r"Computation:\s*(" + NUM + r") steps/s")),
    ("collection_s", re.compile(r"collection:\s*(" + NUM + r")s")),
    ("learning_s", re.compile(r"learning\s*(" + NUM + r")s\)")),
    ("value_loss", re.compile(r"Value function loss:\s*(" + NUM + r")")),
    ("surrogate_loss", re.compile(r"Surrogate loss:\s*(" + NUM + r")")),
    ("depth_encoder_loss", re.compile(r"Depth encoder loss:\s*(" + NUM + r")")),
    ("depth_actor_loss", re.compile(r"Depth actor loss:\s*(" + NUM + r")")),
    ("yaw_loss", re.compile(r"Yaw loss:\s*(" + NUM + r")")),
    ("delta_yaw_ok", re.compile(r"Delta yaw ok percentage:\s*(" + NUM + r")")),
    ("action_std", re.compile(r"Mean action noise std:\s*(" + NUM + r")")),
    ("reward_total", re.compile(r"Mean reward \(total\):\s*(" + NUM + r")")),
    ("reward_task", re.compile(r"Mean reward \(task\):\s*(" + NUM + r")")),
    ("episode_length", re.compile(r"Mean episode length:\s*(" + NUM + r")")),
    ("terrain_level", re.compile(r"Mean episode terrain_level:\s*(" + NUM + r")")),
    ("total_timesteps", re.compile(r"Total timesteps:\s*(" + NUM + r")")),
    ("iter_time", re.compile(r"Iteration time:\s*(" + NUM + r")s")),
])
REW = re.compile(r"Mean episode rew_(\w+):\s*(" + NUM + r")")


def parse_log(path):
    rows = []
    cur = None
    with open(path, "r", errors="replace") as fh:
        for raw in fh:
            line = ANSI.sub("", raw).strip()
            m = ITER.search(line)
            if m:
                if cur and "iteration" in cur:
                    rows.append(cur)
                cur = {"iteration": int(m.group(1))}
                continue
            if cur is None:
                continue
            for key, pat in PATTERNS.items():
                mm = pat.search(line)
                if mm:
                    cur[key] = float(mm.group(1))
                    break
            else:
                mm = REW.search(line)
                if mm:
                    cur["rew_" + mm.group(1)] = float(mm.group(2))
    if cur and "iteration" in cur:
        rows.append(cur)
    # keep last occurrence per iteration, sort
    by_iter = OrderedDict()
    for r in rows:
        by_iter[r["iteration"]] = r
    rows = [by_iter[k] for k in sorted(by_iter)]
    return rows


def array(rows, key):
    xs, ys = [], []
    for r in rows:
        if key in r:
            xs.append(r["iteration"])
            ys.append(r[key])
    return np.asarray(xs), np.asarray(ys)


def style_axis(ax, title, show_xlabel=False):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(BASELINE)
        ax.spines[side].set_linewidth(0.8)
    ax.grid(True, color=GRID, linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=8, colors=INK2, length=3, width=0.7)
    if show_xlabel:
        ax.set_xlabel("iteration", fontsize=8, color=INK2)
    ax.set_title(title, loc="left", fontsize=10.5, color=INK, pad=6)
    ax.margins(x=0.02, y=0.14)


def draw_panel(ax, rows, series, title, show_xlabel=False):
    """series: list of (label, key, color)."""
    style_axis(ax, title, show_xlabel)
    plotted = []
    for label, key, color in series:
        xs, ys = array(rows, key)
        if len(xs) == 0:
            continue
        ax.plot(xs, ys, color=color, linewidth=1.8, solid_capstyle="round",
                zorder=2, label=label)
        plotted.append((label, float(ys[-1]), float(xs[-1]), color))
    if len(plotted) >= 2:
        ax.legend(frameon=False, fontsize=7.5, labelcolor=INK2,
                  handlelength=1.4, borderaxespad=0.4, loc="best")
        # direct labels at line ends, in text ink (identity not by color alone).
        # Resolve overlaps in data coordinates so labels never stack.
        lo, hi = ax.get_ylim()
        span = max(hi - lo, 1e-9)
        min_gap = 0.085 * span
        items = sorted(plotted, key=lambda p: p[1])
        targets = []
        for _, y, *_ in items:
            t = y if not targets else max(y, targets[-1] + min_gap)
            targets.append(min(t, hi - 0.04 * span))
        x_last = max(p[2] for p in plotted)
        x_first = min(p[2] for p in plotted)
        x_text = x_last + 0.02 * max(x_last - x_first, 1)
        for (label, _, _, _), t in zip(items, targets):
            ax.text(x_text, t, label, fontsize=7, color=INK2,
                    va="center", ha="left", clip_on=False)
    return plotted


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", action="append",
                    help="log path, optionally with an iteration offset "
                         "suffix, e.g. setup-logs/run2.log:6000. "
                         "Repeat to stitch resumed runs together.")
    ap.add_argument("--label", help="run label used in the chart title")
    ap.add_argument("--mode", choices=["auto", "base", "student"],
                    default="auto", help="panel layout (auto-detected)")
    ap.add_argument("--out", default=os.path.join(
        here, "plots", "train-101-01-base.png"))
    args = ap.parse_args()

    specs = args.log or [os.path.join(
        here, "setup-logs", "train-101-01-base.log")]

    merged = {}
    seams = []
    for spec in specs:
        path, sep, off = spec.rpartition(":")
        if sep and off.lstrip("-").isdigit():
            offset = int(off)
        else:
            path, offset = spec, 0
        if offset > 0:
            seams.append(offset)
        for r in parse_log(path):
            if offset:
                r = dict(r)
                r["iteration"] += offset
            merged[r["iteration"]] = r
    rows = [merged[k] for k in sorted(merged)]
    if not rows:
        raise SystemExit("no iteration blocks found in " + ", ".join(specs))

    if args.label:
        label = args.label
    elif len(specs) == 1:
        label = os.path.splitext(os.path.basename(specs[0]))[0]
        label = label[6:] if label.startswith("train-") else label
    else:
        label = "combined run"

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    csv_path = os.path.splitext(args.out)[0] + ".csv"
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    keys = ["iteration"] + [k for k in keys if k != "iteration"]
    with open(csv_path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)

    # downsample for plotting only
    step = max(1, len(rows) // 3000)
    plot_rows = rows[::step]
    if plot_rows[-1] is not rows[-1]:
        plot_rows.append(rows[-1])

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.size": 9,
        "text.color": INK,
        "axes.labelcolor": INK2,
    })

    mode = args.mode
    if mode == "auto":
        mode = "student" if any("depth_actor_loss" in r for r in rows) else "base"

    if mode == "student":
        panels = [
            ("Total reward", [("reward_total", "reward_total", SERIES[0])], False),
            ("Episode length", [("episode_length", "episode_length", SERIES[0])], False),
            ("Terrain level", [("terrain_level", "terrain_level", SERIES[0])], False),
            ("Tracking rewards", [
                ("goal vel", "rew_tracking_goal_vel", SERIES[0]),
                ("yaw", "rew_tracking_yaw", SERIES[1])], False),
            ("Penalties", [
                ("collision", "rew_collision", SERIES[0]),
                ("action rate", "rew_action_rate", SERIES[1]),
                ("feet stumble", "rew_feet_stumble", SERIES[2])], False),
            ("Action noise std", [("std", "action_std", SERIES[0])], False),
            ("Depth actor loss", [("depth actor", "depth_actor_loss", SERIES[0])], False),
            ("Yaw loss", [("yaw loss", "yaw_loss", SERIES[0])], False),
            ("Delta yaw ok (fraction)", [("ok", "delta_yaw_ok", SERIES[0])], False),
            ("Depth encoder loss", [("encoder", "depth_encoder_loss", SERIES[0])], False),
            ("Iteration time", [("seconds", "iter_time", SERIES[0])], False),
            ("Computation", [("steps/s", "steps_per_s", SERIES[0])], False),
        ]
        ncols = 4
    else:
        panels = [
            ("Total reward", [("reward_total", "reward_total", SERIES[0])], False),
            ("Episode length", [("episode_length", "episode_length", SERIES[0])], False),
            ("Terrain level", [("terrain_level", "terrain_level", SERIES[0])], False),
            ("Tracking rewards", [
                ("goal vel", "rew_tracking_goal_vel", SERIES[0]),
                ("yaw", "rew_tracking_yaw", SERIES[1])], False),
            ("Penalties", [
                ("collision", "rew_collision", SERIES[0]),
                ("action rate", "rew_action_rate", SERIES[1]),
                ("feet stumble", "rew_feet_stumble", SERIES[2])], False),
            ("Action noise std", [("std", "action_std", SERIES[0])], False),
            ("Value function loss", [("value loss", "value_loss", SERIES[0])], True),
            ("Surrogate loss", [("surrogate loss", "surrogate_loss", SERIES[0])], False),
            ("Iteration time", [("seconds", "iter_time", SERIES[0])], False),
        ]
        ncols = 3

    fig, axes = plt.subplots(3, ncols, figsize=(5 * ncols, 10),
                             facecolor=SURFACE)
    for i, (ax, (title, series, logy)) in enumerate(zip(axes.flat, panels)):
        draw_panel(ax, plot_rows, series, title,
                   show_xlabel=i >= 2 * ncols)
        if logy:
            ax.set_yscale("log")

    for seam in sorted(set(seams)):
        for ax in axes.flat:
            ax.axvline(seam, color=BASELINE, linewidth=0.9,
                       linestyle=(0, (4, 3)), zorder=1)

    last = rows[-1]
    sub = (f"iteration {last['iteration']}   ·   "
           f"total timesteps {int(last.get('total_timesteps', 0)):,}   ·   "
           f"last iteration {last.get('iter_time', float('nan')):.2f}s")
    if seams:
        sub += "   ·   dashed = resume (env state not restored)"
    fig.text(0.01, 0.975, f"Extreme Parkour — training run {label}",
             fontsize=14, color=INK, ha="left", va="top")
    fig.text(0.01, 0.945, sub, fontsize=9, color=INK2, ha="left", va="top")
    fig.tight_layout(rect=[0, 0, 0.985, 0.925])
    fig.savefig(args.out, dpi=160, facecolor=SURFACE, bbox_inches="tight")
    print(f"saved: {args.out}")
    print(f"saved: {csv_path}")
    print(f"iterations: {len(rows)}  (latest {last['iteration']})")
    for key in ("reward_total", "episode_length", "terrain_level", "iter_time"):
        if key in last:
            print(f"  {key}: {last[key]:.4f}")


if __name__ == "__main__":
    main()
