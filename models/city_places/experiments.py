"""Draw the charts and print the numbers in the README.

Run with: python models/city_places/experiments.py
"""

from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
from model import City

FOLDER = Path(__file__).parent
BLUE, INK, GREY, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"
CITIES, RUNS = 10, 10
TOP, PLACES = 3, 30


def one_run(copying, habit, city_seed, seed, days):
    """Run one city and return (share, winners) for each number of days in `days`."""
    city = City(copying=copying, habit=habit, city_seed=city_seed, rng=seed)
    results = []
    for day in days:
        city.run_until(day)
        winners = {place.cell.coordinate for place in city.busiest(TOP)}
        results.append((city.top_share(TOP), winners))
    return results


def many_runs(copying, habit=0.5, days=(200,), runs=RUNS):
    """Run every city several times. Return the shares and overlap for each day."""
    seeds = [(city, seed) for city in range(CITIES) for seed in range(runs)]
    with ProcessPoolExecutor() as pool:
        jobs = [
            pool.submit(one_run, copying, habit, city, seed, days)
            for city, seed in seeds
        ]
        results = [job.result() for job in jobs]

    summary = []
    for i in range(len(days)):
        shares = [result[i][0] for result in results]
        winners = {
            key: result[i][1] for key, result in zip(seeds, results, strict=True)
        }
        summary.append((shares, average_overlap(winners, runs)))
    return summary


def average_overlap(winners, runs):
    """Return how much of the top places two runs of the same city share."""
    overlaps = []
    for city in range(CITIES):
        for first, second in combinations(range(runs), 2):
            same = winners[city, first] & winners[city, second]
            overlaps.append(len(same) / TOP)
    return average(overlaps)


def average(numbers):
    """Return the average of a list of numbers."""
    return sum(numbers) / len(numbers)


def draw_maps():
    """Show the same city after 200 days with no, some and strong copying."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    for ax, copying in zip(axes, (0, 1, 2), strict=True):
        city = City(copying=copying, city_seed=1, rng=1)
        homes = [person.home.coordinate for person in city.people]
        places = [place.cell.coordinate for place in city.place_list]
        city.run_for(200)
        ax.scatter(*zip(*homes, strict=True), s=5, color="#c4c4c4", linewidths=0)
        ax.scatter(
            *zip(*places, strict=True),
            s=[place.visits / 12 for place in city.place_list],
            color=BLUE,
            alpha=0.75,
            edgecolors="white",
        )
        title = f"Copying {copying}: top {TOP} get {city.top_share(TOP):.0%}"
        ax.set_title(title, loc="left", color=INK, fontsize=11)
        ax.set(xlim=(-2, 31), ylim=(-2, 31), xticks=[], yticks=[], aspect="equal")
        ax.spines[:].set_color(GRID)
    note = "Blue: places, larger with more visits. Grey: homes."
    fig.text(0.5, 0.02, note, ha="center", color=GREY)
    fig.savefig(FOLDER / "maps.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def compare_copying():
    """Print and plot the results after 200 days for each level of copying."""
    levels = [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2]
    print("After 200 days\ncopying  top 3 share (lowest-highest)  same top 3")
    rows = []
    for copying in levels:
        ((shares, overlap),) = many_runs(copying)
        rows.append((average(shares), min(shares), max(shares), overlap))
        print("{:7}  {:.0%} ({:.0%}-{:.0%})  {:.0%}".format(copying, *rows[-1]))
    mean, low, high, overlap = zip(*rows, strict=True)

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    top.fill_between(levels, low, high, color=BLUE, alpha=0.1, linewidth=0)
    top.plot(levels, mean, color=BLUE, linewidth=2)
    style(
        top,
        f"Visits that go to the {TOP} busiest of {PLACES} places "
        "(line: average, shading: lowest to highest)",
        "perfectly even",
    )
    bottom.plot(levels, overlap, color=BLUE, linewidth=2)
    style(
        bottom,
        f"Same {TOP} busiest places in two runs of the same city (average overlap)",
        "pure luck",
    )
    bottom.set_xlabel("Copying: how much popularity counts", color=GREY)
    fig.tight_layout()
    fig.savefig(FOLDER / "sweep.png", dpi=150)
    plt.close(fig)


def style(ax, title, reference):
    """Give both charts the same look, with a dashed line at 10%."""
    ax.set_title(title, loc="left", color=INK, fontsize=11)
    ax.axhline(TOP / PLACES, color=GREY, linewidth=1.5, dashes=(6, 4), zorder=1)
    ax.text(2, 0.08, f"{reference}: 10%", color=GREY, ha="right", va="top")
    ax.set(xlim=(0, 2), ylim=(0, 1))
    ax.yaxis.set_major_formatter("{x:.0%}")
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=GREY, length=0, pad=8)
    ax.spines[:].set_visible(False)


def compare_days():
    """Print what changes when the city runs for longer."""
    days = (50, 200, 1000)
    print("\ncopying  days  top 3 share  same top 3")
    for copying in (0, 1, 2):
        results = many_runs(copying, days=days, runs=5)
        for day, (shares, overlap) in zip(days, results, strict=True):
            print(f"{copying:7}  {day:4}  {average(shares):11.0%}  {overlap:10.0%}")


def compare_habits():
    """Print how habit changes the result when copying is strong."""
    days = (200, 2000)
    print("\nhabit  days  top 3 share (copying 2)")
    for habit in (0, 0.9):
        results = many_runs(2, habit=habit, days=days, runs=2)
        for day, (shares, _) in zip(days, results, strict=True):
            print(f"{habit:5}  {day:4}  {average(shares):.0%}")


if __name__ == "__main__":
    draw_maps()
    compare_copying()
    compare_days()
    compare_habits()
