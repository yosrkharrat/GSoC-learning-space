# Design: why do a few places get all the visitors?

**Question.** Every place in a city is equally good, but people partly copy each other. How much copying does it take before a few places win, and does the same place win every time?

**Rules**
- The city is a grid. People have a home and places have a cell, both chosen at random.
- Each day, everyone visits one place.
- Half the time (`habit`), a person returns to a place they know. Places they went to more often are more likely.
- Otherwise, they pick a place with chances proportional to `closeness × (visits so far + 1) ** copying`.
- Everyone sees the popularity of that morning, so the order in which people choose doesn't matter.

**Measures**
- Share of all visits that go to the 3 busiest places. 10% would be perfectly even with 30 places.
- Same city, different luck: how many of the 3 busiest places are the same from one run to another? Pure luck would give 10%.

**Left out on purpose:** crowding, groups of friends, places of different quality, opening hours.

**Approaches considered**
- People look at visits *so far* (like the number of reviews on a map app), or only at *yesterday's* visitors. Picked "so far", because it is how people usually see popularity.
- Habit as a separate choice, or as one more term in the formula. Picked a separate choice, because it is easier to explain and is a known idea in research on human mobility (exploration and preferential return).
