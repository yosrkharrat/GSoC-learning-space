"""A city where places can be full, and a full place looks like a good place.

People come earlier after finding a place full, and keep doing so because it works.
Unless drift_back is used, the average hour can therefore only fall. The questions are
how fast it falls, and whether it helps anyone.

Run this file for a quick check: python models/crowded_city/model.py
"""

import math
import random

import mesa
from mesa.discrete_space import CellAgent, FixedAgent, OrthogonalMooreGrid

REACH = 8  # in cells: how quickly a place loses its appeal with distance


class Place(FixedAgent):
    """Somewhere to go, such as a café, with a fixed number of seats."""

    def __init__(self, model, cell, seats):
        super().__init__(model)
        self.cell = cell
        self.seats = seats
        self.guests = 0  # people here during this hour
        self.visits = 0  # people who got a seat since day 1
        self.seated_today = 0
        self.turned_away_today = 0

    def has_room(self):
        """Return True if there is a free seat during this hour."""
        return self.guests < self.seats


class Person(CellAgent):
    """Someone who goes out once a day, at their own hour."""

    def __init__(self, model, home, hour):
        super().__init__(model)
        self.home = home
        self.cell = home
        self.preferred_hour = hour  # 0 is opening time
        self.hour = hour  # when I go out now
        # Places I like. The more often a place is in the list, the more I like it
        self.history = []
        self.closeness = [
            math.exp(-self.distance_to(place) / REACH) for place in model.place_list
        ]

    def distance_to(self, place):
        """Return the distance from my home to a place, in cells."""
        return math.dist(self.home.coordinate, place.cell.coordinate)

    def choose_place(self):
        """Go back to a place I like, or pick one that is close and popular."""
        if self.history and self.random.random() < self.model.habit:
            return self.random.choice(self.history)
        appeal = [
            close * popular
            for close, popular in zip(self.closeness, self.model.popularity)
        ]
        return self.random.choices(self.model.place_list, weights=appeal)[0]

    def stay_at(self, place):
        """Take a seat."""
        self.cell = place.cell
        self.history.append(place)
        place.guests += 1
        place.visits += 1
        place.seated_today += 1

    def step(self):
        """Go out from home and try to get a seat."""
        self.cell = self.home
        place = self.choose_place()
        if place.has_room():
            self.stay_at(place)
            # By default I keep coming early, because it works
            if (
                self.hour < self.preferred_hour
                and self.random.random() < self.model.drift_back
            ):
                self.hour += 1
        else:
            place.turned_away_today += 1
            self.find_full(place)

    def find_full(self, full_place):
        """React to a full place: like it more, come earlier, maybe go nearby."""
        # A full place must be good, so I'm more likely to come back
        self.history.append(full_place)
        # Next time I come earlier, to get a seat
        self.hour = max(0, self.hour - 1)

        if self.random.random() < self.model.try_nearby:
            other = self.model.closest_other(full_place)
            if other.has_room():
                self.stay_at(other)
        # Otherwise I go home


class City(mesa.Model):
    """A city where people compete for seats.

    Args:
        n_people: Number of people.
        n_places: Number of places.
        size: Number of rows and columns of the grid.
        seats: Seats in each place, for each hour.
        hours: Opening hours in a day.
        try_nearby: Chance that someone who finds a place full tries the closest
            other place. At 0 everyone goes home, and at 1 everyone tries.
        drift_back: Chance that someone who comes early and gets a seat comes one hour
            later next time, until they are back at the hour they prefer. At 0
            people keep coming early, because it works.
        copying: How much popularity counts when choosing a place.
        habit: Chance that someone returns to a place they like.
        city_seed: Seed for the map and the first hours, to compare runs in the
            same city.
        rng: Seed for everything else.
    """

    def __init__(
        self,
        n_people=200,
        n_places=30,
        size=30,
        seats=2,
        hours=8,
        try_nearby=0.0,
        drift_back=0.0,
        copying=1.0,
        habit=0.5,
        city_seed=None,
        rng=None,
    ):
        super().__init__(rng=rng)
        self.hours = hours
        self.try_nearby = try_nearby
        self.drift_back = drift_back
        self.copying = copying
        self.habit = habit
        self.grid = OrthogonalMooreGrid((size, size), torus=False, random=self.random)

        map_random = self.random if city_seed is None else random.Random(city_seed)
        cells = self.grid.all_cells.cells
        self.place_list = list(
            Place.create_agents(
                self, n_places, map_random.sample(cells, n_places), seats
            )
        )
        Person.create_agents(
            self,
            n_people,
            map_random.choices(cells, k=n_people),
            map_random.choices(range(hours), k=n_people),
        )
        self.popularity = []
        self.full_shares = []  # share_turned_away() of every day so far

    @property
    def people(self):
        """Everyone in the city."""
        return self.agents_by_type[Person]

    @property
    def turned_away(self):
        """The number of people who found their first choice full today."""
        return sum(place.turned_away_today for place in self.place_list)

    def step(self):
        """Live one day, hour by hour."""
        for place in self.place_list:
            place.seated_today = 0
            place.turned_away_today = 0
        self.popularity = [
            (place.visits + 1) ** self.copying for place in self.place_list
        ]
        # Decided in the morning, so changing my hour only counts from tomorrow
        groups = [
            self.people.select(lambda person, hour=hour: person.hour == hour)
            for hour in range(self.hours)
        ]
        for group in groups:
            for place in self.place_list:
                place.guests = 0
            group.shuffle_do("step")
        self.full_shares.append(self.share_turned_away())

    def closest_other(self, place):
        """Return the place that is closest to this one."""
        others = [other for other in self.place_list if other is not place]
        return min(
            others,
            key=lambda other: math.dist(other.cell.coordinate, place.cell.coordinate),
        )

    def average_hour(self):
        """Return the average hour at which people go out."""
        return sum(person.hour for person in self.people) / len(self.people)

    def share_turned_away(self):
        """Return the share of people who found their first choice full today."""
        return self.turned_away / len(self.people)

    def top_share(self, count=3):
        """Return the share of all visits that went to the busiest places."""
        visits = sorted((place.visits for place in self.place_list), reverse=True)
        return sum(visits[:count]) / sum(visits) if sum(visits) else 0.0


if __name__ == "__main__":
    for try_nearby in (0, 1):
        city = City(try_nearby=try_nearby, city_seed=1, rng=1)
        print(f"\ntry_nearby = {try_nearby}\n day  average hour  turned away")
        for day in (1, 10, 50, 100, 200):
            city.run_until(day)
            print(
                f"{day:4}  {city.average_hour():12.1f}  {city.share_turned_away():11.0%}"
            )
