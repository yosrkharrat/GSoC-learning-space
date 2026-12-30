# Schelling segregation model

Two groups of people live on a grid. On each step, everyone looks at the people around them and moves to a random empty cell if too few are from their own group. Nobody asks for separate neighbourhoods, but they appear anyway.

I chose this model because it is a classic, it is short, and it shows how simple rules for each person can lead to something nobody planned.

## Results

Each person only wants 30% of their neighbours to be from their own group. In this run, everyone is happy after 8 steps, and the average share of similar neighbours has gone from 52% to 72%.

![The grid before and after](before_after.png)

I then changed how many similar neighbours people want, with 20 runs for each value:

![Separation and unhappiness for each value](sweep.png)

- **From 30% to 75%,** the groups separate much more than anyone asked for. When people want 50%, they end up with 86%.
- **From 80%,** no run settled within 200 steps. About 9 out of 10 empty cells are refused, so most people keep moving. At 80%, small neighbourhoods appear but break up again. From 90%, the groups stay mixed.
- **The line has flat parts and a sudden drop,** because a person has at most 8 neighbours. With 8 neighbours, wanting 45% or 50% both mean needing 4 of them, so the results are the same. Wanting 75% means needing 6, but just above 75% means needing 7, and that is where the line drops.

## How it works

- `Person` is a `CellAgent` with a group. Someone without neighbours counts as happy.
- `Schelling` is the `Model`. It uses an `OrthogonalMooreGrid` of 20 × 20 cells, with one person per cell, about 80% of the cells filled and opposite edges joined.
- `shuffle_do("step")` lets everyone act once per step, in a new random order.

## Run it

```bash
python models/schelling/model.py        # one quick run
python models/schelling/experiments.py  # both charts, about 30 seconds
```

It needs `mesa` and `matplotlib`. I used Mesa 4.0.0a3.dev. The model also runs on Mesa 3.5.5, but the same seed gives a different run there.

## What I learned

Nobody in this model wants separate neighbourhoods, and they appear anyway. So the result for the group can be very different from what each person wants.

It also showed me that a rule can stop working when it is pushed too far: when people are too picky, nobody settles.

## AI use

Claude wrote the code, the experiments and this README, including the text under "What I learned".
