# Why do a few places get all the visitors?

In this city, every place is equally good. People still end up in the same few, because they partly copy each other. This model asks how much copying that takes, and whether the same places win every time.

I picked this question because it is close to my research on predicting which place people will visit next.

## Results

![The same city with no, some and strong copying](maps.png)

I ran 10 cities 10 times each for every level of copying, with 200 people, 30 places and 200 days.

![Concentration and repeatability for each level of copying](sweep.png)

- **A little copying changes little.** Without copying, the 3 busiest places get 13% of the visits, and perfectly even would be 10%. At `copying=0.5`, they get 16%.
- **The turning point is around 1.** At 1, a place with twice the visits is twice as attractive, and the top 3 get 24%. Above 1, it is more than twice as attractive, so the leaders keep pulling ahead. At 2, the top 3 get 79% after 200 days and about 90% after 1,000.
- **Strong copying locks in early luck.** Without copying, two runs of the same city agree more and more on the 3 busiest places: 27% of them are the same after 50 days, and 51% after 1,000. Location slowly decides. At `copying=2`, it stays at 22%. Pure luck would give 10%, so location still helps a little.
- **Habit slows the winners down.** At `copying=2`, if nobody has habits, the top 3 get 97% after 200 days. If people return to a place they know 9 times out of 10, the top 3 get 26%, and 32% after 2,000 days. It is still growing, so I can't say that habit prevents the takeover, only that it delays it.

## How it works

Each day, everyone visits one place:

1. Half the time (`habit`), they go back to a place they know. Places they visited more often are more likely.
2. Otherwise, they pick any place, with chances proportional to `closeness × (visits so far + 1) ** copying`.

`Person` is a `CellAgent` that moves between places, and `Place` is a `FixedAgent` that counts its visits. `city_seed` fixes the map, so the same city can be run again with different luck.

Returning to known places or exploring new ones is a known idea in research on how people move ([Song et al., 2010](https://doi.org/10.1038/nphys1760)).

## What it leaves out

Places never get full, they are all equally good, and people choose alone. The numbers depend on these choices and on the settings, so they show how copying can work. They don't predict what happens in a real city.

## Run it

```bash
python models/city_places/model.py        # quick look
python models/city_places/experiments.py  # charts and numbers, about a minute on 10 cores
python -m pytest models/city_places       # tests
```

It needs `mesa`, `matplotlib` and `pytest`. I used Mesa 4.0.0a4.dev (commit 5f12b215). The model also runs on Mesa 3.5.5, but the same seed gives a different run there.

## What I learned

I ran the model again without habit (`habit=0`, 100 days, same city). With `copying=1.5`, the top 3 went from 45% to 73% of the visits. Without copying, habit changed nothing. So a setting can matter a lot in one situation and not at all in another.

The first explanation of this result was wrong: it said that habit protects small places. Running the city for longer showed that habit mostly slows the winners down.

## AI use

Claude proposed the question and the rules, and wrote the code, the experiments and this README. I picked the question and ran the test without habit. Claude wrote "What I learned" from our discussions.
