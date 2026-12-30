"""People choose places in a city, partly by copying each other.

Run this file for a quick check: python models/city_places/model.py
"""

import math
import random

import mesa
from mesa.discrete_space import CellAgent, FixedAgent, OrthogonalMooreGrid

REACH = 8  # in cells: how quickly a place loses its appeal with distance


class Place(FixedAgent):
    """Somewhere to go, such as a café. All places are equally good."""

    def __init__(self, model, cell):
        super().__init__(model)
        self.cell = cell
        self.visits = 0


class Person(CellAgent):
    """Someone who leaves home once a day to visit a place."""

    def __init__(self, model, home):
        super().__init__(model)
        self.home = home
        self.cell = home
        self.history = []
        self.closeness = [
            math.exp(-self.distance_to(place) / REACH) for place in model.place_list
        ]

    def distance_to(self, place):
        """Return the distance from my home to a place, in cells."""
        return math.dist(self.home.coordinate, place.cell.coordinate)

    def choose_place(self):
        """Go back to a place I know, or pick one that is close and popular."""
        if self.history and self.random.random() < self.model.habit:
            # Each past visit counts once, so my favourites come up more often
            return self.random.choice(self.history)
        appeal = [
            close * popular
            for close, popular in zip(self.closeness, self.model.popularity)
        ]
        return self.random.choices(self.model.place_list, weights=appeal)[0]

    def step(self):
        """Visit one place."""
        place = self.choose_place()
        self.cell = place.cell
        self.history.append(place)
        place.visits += 1


class City(mesa.Model):
    """A city where people choose where to go each day.

    Args:
        n_people: Number of people.
        n_places: Number of places.
        size: Number of rows and columns of the grid.
        copying: How much popularity counts. At 0 people ignore it, and at 1 a place
            with twice the visits is twice as attractive.
        habit: Chance that someone returns to a place they know.
        city_seed: Seed for the map only, to compare runs in the same city.
        rng: Seed for everything else.
    """

    def __init__(
        self,
        n_people=200,
        n_places=30,
        size=30,
        copying=1.0,
        habit=0.5,
        city_seed=None,
        rng=None,
    ):
        super().__init__(rng=rng)
        self.copying = copying
        self.habit = habit
        self.grid = OrthogonalMooreGrid((size, size), torus=False, random=self.random)

        map_random = self.random if city_seed is None else random.Random(city_seed)
        cells = self.grid.all_cells.cells
        self.place_list = list(
            Place.create_agents(self, n_places, map_random.sample(cells, n_places))
        )
        Person.create_agents(self, n_people, map_random.choices(cells, k=n_people))
        self.popularity = []

    @property
    def people(self):
        """Everyone in the city."""
        return self.agents_by_type[Person]

    def step(self):
        """Live one day."""
        # Everyone sees the popularity of this morning, so the order doesn't matter
        self.popularity = [
            (place.visits + 1) ** self.copying for place in self.place_list
        ]
        self.people.do("step")

    def busiest(self, count=3):
        """Return the places with the most visits, busiest first."""
        return sorted(self.place_list, key=lambda p: p.visits, reverse=True)[:count]

    def top_share(self, count=3):
        """Return the share of all visits that went to the busiest places."""
        total = sum(place.visits for place in self.place_list)
        if total == 0:
            return 0.0
        return sum(place.visits for place in self.busiest(count)) / total


if __name__ == "__main__":
    print("Share of visits to the 3 busiest of 30 places after 100 days")
    for copying in (0, 0.5, 1, 1.5, 2):
        city = City(copying=copying, city_seed=1, rng=1)
        city.run_for(100)
        print(f"copying {copying:3}: {city.top_share():.0%}")
