"""An interactive page for the crowded city: solara run models/crowded_city/app.py"""

import solara
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
from mesa.visualization import Slider, SolaraViz, SpaceRenderer
from mesa.visualization.components import AgentPortrayalStyle
from mesa.visualization.utils import update_counter
from model import City, Place

BLUE, ORANGE, GREY, GRID = "#257de0", "#f47230", "#666666", "#e6e6e6"


def portrayal(agent):
    """Draw places as circles, and people as small dots at their homes."""
    if isinstance(agent, Place):
        return AgentPortrayalStyle(
            color=ORANGE if agent.turned_away_today else BLUE,
            size=20 + 25 * agent.seated_today,
            alpha=0.8,
            zorder=2,
        )
    x, y = agent.home.coordinate
    return AgentPortrayalStyle(x=x, y=y, color="#c4c4c4", size=5, zorder=1)


def clean_map(ax):
    """Hide the axes and explain the colours."""
    ax.set_axis_off()
    ax.set(xlim=(-1.5, 30.5), ylim=(-1.5, 30.5))  # room for circles at the edge
    ax.set_title(
        "Today: larger places seated more people.\n"
        "Orange places turned someone away. Grey dots are homes.",
        loc="left",
        fontsize=10,
        color=GREY,
    )


def create_model(**settings):
    """Return a new city. The page calls this at the start and on every reset."""
    return City(**settings)


def create_renderer(model):
    """Return the map of the city."""
    renderer = SpaceRenderer(model, backend="matplotlib")
    renderer.setup_structure(alpha=0)
    renderer.setup_agents(portrayal)
    renderer.post_process = clean_map
    return renderer.render()


def new_chart(title):
    """Return an empty chart, in the same style for both."""
    fig = Figure(figsize=(6, 3.4), layout="tight")
    ax = fig.subplots()
    ax.set_title(title, loc="left", fontsize=11)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=GREY, length=0)
    ax.spines[:].set_visible(False)
    return fig, ax


@solara.component
def PeoplePerHour(model):
    """Show when people plan to go out next, and how many seats there are."""
    update_counter.get()  # redraw after every step
    fig, ax = new_chart("When people plan to go out next")
    planned = [person.hour for person in model.people]
    hours = range(model.hours)
    ax.bar(hours, [planned.count(hour) for hour in hours], color=BLUE, width=0.7)
    seats = sum(place.seats for place in model.place_list)
    ax.axhline(seats, color=GREY, linewidth=1.5, dashes=(6, 4))
    ax.text(
        model.hours - 0.5, seats, f"{seats} seats", color=GREY, ha="right", va="bottom"
    )
    ax.set_xlabel("Hour (0 is opening time)", color=GREY)
    ax.set_ylim(0, max(len(planned), seats * 1.15))
    ax.set_xticks(hours)
    solara.FigureMatplotlib(fig)


@solara.component
def FirstChoiceFull(model):
    """Show how many people found their first choice full, day by day."""
    update_counter.get()  # redraw after every step
    fig, ax = new_chart("People who find their first choice full")
    days = range(1, len(model.full_shares) + 1)
    ax.plot(days, model.full_shares, color=ORANGE, linewidth=2)
    ax.set_xlabel("Day", color=GREY)
    ax.set_xlim(1, max(20, len(model.full_shares)))
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter("{x:.0%}")
    solara.FigureMatplotlib(fig)


model_params = {
    "rng": {"type": "InputText", "value": 1, "label": "Random seed"},
    "try_nearby": Slider("Chance to try a place nearby", 0.0, 0.0, 1.0, 0.1),
    "drift_back": Slider("Chance to go back to a later hour", 0.0, 0.0, 1.0, 0.1),
    "copying": Slider("Copying: how much popularity counts", 1.0, 0.0, 2.0, 0.25),
    "habit": Slider("Habit: chance to return to a liked place", 0.5, 0.0, 1.0, 0.1),
    "seats": Slider("Seats per place, for each hour", 2, 1, 6, 1),
    "n_people": Slider("People", 200, 50, 300, 50),
}

page = SolaraViz(
    create_model,
    create_renderer,
    components=[(PeoplePerHour, 0), (FirstChoiceFull, 0)],
    model_params=model_params,
    name="Does coming earlier help you get a seat?",
)
page  # noqa: B018
