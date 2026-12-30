# Does coming earlier help you get a seat?

When a café is full, people don't always avoid it. Many think "it's full, so it must be good" and come earlier next time. This model asks what happens when everyone does that.

It builds on [my first city model](../city_places), where people choose places that are close and popular.

## Results

I ran 20 cities for 200 days, with 200 people, 30 places, 2 seats per place for each hour, and 8 opening hours.

![The average hour gets earlier and more people find their first choice full](race.png)

- **Coming earlier doesn't help when others do it too.** The average hour goes from 3.5 to 0.8, close to opening time. At the start, 8% of people find their first choice full. After 200 days, it is 50%.
- **The seats are there, but at the wrong time.** In one city, 155 of the 200 people end up planning to go at opening time, and the later hours are almost empty.
- **A plan B doesn't calm the race.** If everyone who finds a place full tries the closest other place, the hour gets earlier just as fast, and 54% find their first choice full.

## Try it

The interactive page shows the city, when people plan to go out, and how many find their first choice full. After moving a slider, press Reset to start a new city with that setting. In this picture, 81 days have passed. There are 60 seats for each hour, but far more people want to go at opening time.

![The interactive page after 81 days](page.png)

## The assumption behind it

In this model, people who come early keep coming early, because it works. So the hour can only get earlier, and part of the result follows from that rule.

To see how much, I let early people slowly go back to the hour they prefer (`drift_back`). This is the share who find their first choice full after 200 days:

| Chance to come one hour later after getting a seat | `copying=1` | `copying=2` |
|---|---|---|
| 0 (the main model) | 50% | 66% |
| 10% | 19% | 50% |
| 50% | 12% | 35% |

At `copying=1`, the race gets much weaker if people sometimes go back. At `copying=2`, many people still find their first choice full, probably because popular places attract more people than they have seats.

## How it works

Each day, everyone goes out once, at their own hour, to a place they choose:

1. If there is a free seat, they stay.
2. If the place is full, they like it more, and come one hour earlier next time.
3. That same day, they try the closest other place with a chance of `try_nearby`. Otherwise they go home.

People who go out at the same hour arrive in random order. Everyone's hour is fixed in the morning, so nobody goes out twice in a day.

## What it leaves out

Everyone stays for one hour, all places have the same number of seats, and nobody learns which hours are quiet. People go alone. The numbers depend on these choices, and they don't predict what happens in a real city.

## Run it

```bash
solara run models/crowded_city/app.py      # interactive page
python models/crowded_city/model.py        # quick look
python models/crowded_city/experiments.py  # chart and numbers, about half a minute
python -m pytest models/crowded_city       # tests
```

It needs `mesa[viz]` and `pytest`. I used Mesa 4.0.0a4.dev (commit 5f12b215).

## What I learned

Something that works for one person can stop working when everyone does it. There are enough seats over the day, but not at the hour everyone wants.

The biggest weakness is that people here can go out at any hour. Real people have work, classes and lunch breaks, so many of them can't come one hour earlier. A better version would give people different free hours, and ask who ends up without a seat.

A model also gives back what you put in. People never go back to a later hour unless `drift_back` is used, so the average hour has to fall.

## AI use

The main rule is my idea: a full place looks good, so people come earlier next time, and keep doing it because it works. Claude helped me turn it into a model, and wrote the code, the tests, the experiments and this README. The point about working hours is mine. Claude wrote "What I learned" from our discussions.
