"""Draw the two charts in the README: python models/schelling/experiments.py"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from model import Schelling

FOLDER = Path(__file__).parent
BLUE, ORANGE = "#257de0", "#f47230"
INK, GREY, GRID = "#191919", "#666666", "#e6e6e6"
RUNS = 20
MAX_STEPS = 200


def draw_map(ax, model, title):
    """Colour each cell by the group of the person living there."""
    width, height = model.grid.dimensions
    image = [[float("nan")] * width for _ in range(height)]
    for person in model.agents:
        x, y = person.cell.coordinate
        image[y][x] = person.group
    ax.pcolormesh(
        image, cmap=ListedColormap([BLUE, ORANGE]), vmin=0, vmax=1, edgecolors="white"
    )
    ax.set_aspect("equal")
    ax.set_axis_off()
    ax.set_title(title, loc="left", color=INK, fontsize=11)


def before_and_after():
    """Show one run before anyone moves and after everyone has settled."""
    model = Schelling(min_similar=0.3, rng=1)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.7))
    draw_map(axes[0], model, f"Start: {model.separation():.0%} similar neighbours")
    steps = model.run_until_settled()
    draw_map(axes[1], model, f"After {steps} steps: {model.separation():.0%} similar")
    for color, label in ((BLUE, "Group 0"), (ORANGE, "Group 1")):
        axes[0].plot([], [], "s", color=color, label=label)
    fig.legend(loc="lower center", ncols=2, frameon=False, labelcolor=GREY)
    fig.savefig(FOLDER / "before_after.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def sweep():
    """Return the average result for each min_similar from 0% to 100%."""
    rows = []
    print("min_similar  separation (lowest-highest)  unhappy  settled runs")
    for i in range(21):
        min_similar = i / 20
        separation, unhappy = [], []
        for seed in range(RUNS):
            model = Schelling(min_similar=min_similar, rng=seed)
            model.run_until_settled(MAX_STEPS)
            separation.append(model.separation())
            unhappy.append(model.unhappy())
        mean = sum(separation) / RUNS
        rows.append(
            (min_similar, mean, min(separation), max(separation), sum(unhappy) / RUNS)
        )
        print(
            f"{min_similar:11.0%}  {mean:10.0%} ({min(separation):.0%}-"
            f"{max(separation):.0%})  {rows[-1][4]:15.0%}  {unhappy.count(0):8}/{RUNS}"
        )
    return rows


def draw_sweep(rows):
    """Plot separation and unhappiness against min_similar."""
    x, mean, low, high, unhappy = zip(*rows, strict=True)
    fig, axes = plt.subplots(2, 1, figsize=(8, 6.5), sharex=True)
    axes[0].fill_between(x, low, high, color=BLUE, alpha=0.1, linewidth=0)
    axes[0].plot(x, mean, color=BLUE, linewidth=2)
    axes[0].set_title(
        f"Similar neighbours at the end (average of {RUNS} runs, shading: lowest to highest)",
        loc="left",
        color=INK,
    )
    axes[1].plot(x, unhappy, color=BLUE, linewidth=2)
    axes[1].set_title(
        f"People who still want to move after at most {MAX_STEPS} steps",
        loc="left",
        color=INK,
    )
    axes[1].set_xlabel("Smallest share of similar neighbours each person accepts")
    axes[1].xaxis.label.set_color(GREY)
    for ax in axes:
        ax.set_ylim(0, 1.02)
        ax.set_xlim(0, 1)
        ax.xaxis.set_major_formatter("{x:.0%}")
        ax.yaxis.set_major_formatter("{x:.0%}")
        ax.grid(color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=GREY, length=0, pad=8)
        ax.spines[:].set_visible(False)
    fig.tight_layout()
    fig.savefig(FOLDER / "sweep.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    before_and_after()
    draw_sweep(sweep())
