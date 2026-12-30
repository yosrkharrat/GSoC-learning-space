"""Draw the chart and print the numbers in the README.

Run with: python models/crowded_city/experiments.py
"""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib.pyplot as plt
from model import City

FOLDER = Path(__file__).parent
INK, GREY, GRID = "#191919", "#666666", "#e6e6e6"
CHOICES = [(0, "Go home", "#257de0"), (1, "Try a place nearby", "#f47230")]
DAYS, CITIES = 200, 20


def one_run(settings, seed):
    """Return the average hour and the share turned away, for every day."""
    city = City(**settings, city_seed=seed, rng=seed)
    hours, turned_away = [], []
    for _ in range(DAYS):
        city.run_for(1)
        hours.append(city.average_hour())
        turned_away.append(city.share_turned_away())
    return hours, turned_away


def average_days(runs):
    """Return the average over all runs, day by day."""
    return [sum(values) / len(values) for values in zip(*runs, strict=True)]


def many_cities(**settings):
    """Run every city, and return the average hour and share turned away per day."""
    with ProcessPoolExecutor() as pool:
        results = list(pool.map(one_run, [settings] * CITIES, range(CITIES)))
    hours, turned_away = zip(*results, strict=True)
    return average_days(hours), average_days(turned_away)


def show(label, hours, turned_away):
    """Print the first and the last day."""
    print(
        f"{label}: hour {hours[0]:.1f} -> {hours[-1]:.1f}, "
        f"first choice full {turned_away[0]:.0%} -> {turned_away[-1]:.0%}"
    )


def compare_plan_b():
    """Compare going home with trying a place nearby, in a chart."""
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    days = range(1, DAYS + 1)
    for try_nearby, label, color in CHOICES:
        hours, turned_away = many_cities(try_nearby=try_nearby)
        top.plot(days, hours, color=color, linewidth=2, label=label)
        bottom.plot(days, turned_away, color=color, linewidth=2, label=label)
        show(label, hours, turned_away)

    top.set_title("Average hour people go out (0 is opening time)", loc="left")
    top.set_ylim(0, 4)
    top.legend(frameon=False, labelcolor=GREY)
    bottom.set_title("People who find their first choice full", loc="left")
    bottom.set_ylim(0, 1)
    bottom.yaxis.set_major_formatter("{x:.0%}")
    bottom.set_xlabel("Day", color=GREY)
    for ax in (top, bottom):
        ax.title.set_color(INK)
        ax.set_xlim(1, DAYS)
        ax.grid(color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=GREY, length=0, pad=8)
        ax.spines[:].set_visible(False)
    fig.tight_layout()
    fig.savefig(FOLDER / "race.png", dpi=150)
    plt.close(fig)


def compare_drifting():
    """Print what happens if early people slowly go back to the hour they prefer."""
    for copying in (1, 2):
        for drift_back in (0, 0.1, 0.5):
            label = f"copying {copying}, drift_back {drift_back}"
            show(label, *many_cities(copying=copying, drift_back=drift_back))


def count_people_per_hour():
    """Print how many of the 200 people plan to go out at each hour, in one city."""
    city = City(city_seed=1, rng=1)
    for day in (0, DAYS):
        city.run_until(day)
        hours = [person.hour for person in city.people]
        print(f"Day {day}, people per hour:", [hours.count(h) for h in range(8)])


if __name__ == "__main__":
    compare_plan_b()
    compare_drifting()
    count_people_per_hour()
