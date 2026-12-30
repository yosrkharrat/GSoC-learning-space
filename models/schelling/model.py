"""Schelling segregation model: people move when too few neighbours are like them.

Run this file for a quick check: python models/schelling/model.py
"""

import mesa
from mesa.discrete_space import CellAgent, OrthogonalMooreGrid


class Person(CellAgent):
    """Someone who belongs to group 0 or 1 and lives on one cell."""

    def __init__(self, model, cell, group):
        super().__init__(model)
        self.cell = cell
        self.group = group

    def share_alike(self):
        """Return the share of neighbours in my group, or None without neighbours."""
        neighbours = list(self.cell.neighborhood.agents)
        if not neighbours:
            return None
        return sum(other.group == self.group for other in neighbours) / len(neighbours)

    def is_happy(self):
        """Return True if enough neighbours are like me, or if I have none."""
        share = self.share_alike()
        return share is None or share >= self.model.min_similar

    def step(self):
        """Move to a random empty cell if I'm unhappy."""
        if not self.is_happy():
            self.cell = self.model.grid.select_random_empty_cell()


class Schelling(mesa.Model):
    """A grid where two groups of people live.

    Args:
        width: Number of columns.
        height: Number of rows.
        density: Chance that a cell starts with someone on it. Keep it between 0
            and 1, so there are people and empty cells to move to.
        min_similar: Smallest share of similar neighbours a person accepts.
        rng: Seed, to get the same run again.
    """

    def __init__(self, width=20, height=20, density=0.8, min_similar=0.3, rng=None):
        super().__init__(rng=rng)
        self.min_similar = min_similar
        # torus=True joins opposite edges, so everyone has 8 cells around them
        self.grid = OrthogonalMooreGrid(
            (width, height), torus=True, capacity=1, random=self.random
        )
        for cell in self.grid.all_cells:
            if self.random.random() < density:
                Person(self, cell, group=self.random.choice([0, 1]))

    def step(self):
        """Let everyone act once, in random order."""
        self.agents.shuffle_do("step")

    def separation(self):
        """Return the average share of similar neighbours.

        About 0.5 means the groups are mixed, and 1.0 means fully separated.
        People without neighbours are left out.
        """
        shares = [person.share_alike() for person in self.agents]
        shares = [share for share in shares if share is not None]
        return sum(shares) / len(shares)

    def unhappy(self):
        """Return the share of people who want to move."""
        return sum(not person.is_happy() for person in self.agents) / len(self.agents)

    def run_until_settled(self, max_steps=100):
        """Run until nobody wants to move, and return the number of steps taken."""
        for steps in range(max_steps):
            if self.unhappy() == 0:
                return steps
            self.run_for(1)
        return max_steps


if __name__ == "__main__":
    model = Schelling(rng=1)
    print("people:", len(model.agents))
    print(f"before: separation {model.separation():.2f}, unhappy {model.unhappy():.0%}")
    print("steps:", model.run_until_settled())
    print(f"after:  separation {model.separation():.2f}, unhappy {model.unhappy():.0%}")
