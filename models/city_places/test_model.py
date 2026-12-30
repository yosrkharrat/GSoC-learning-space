"""Run with: python -m pytest models/city_places"""

from model import City


def test_everyone_visits_one_place_a_day():
    city = City(n_people=20, n_places=5, rng=1)
    city.run_for(10)
    assert sum(place.visits for place in city.place_list) == 20 * 10


def test_same_seeds_give_the_same_run():
    runs = [City(copying=1, city_seed=3, rng=4) for _ in range(2)]
    for city in runs:
        city.run_for(10)
    first, second = ([place.visits for place in city.place_list] for city in runs)
    assert first == second


def test_city_seed_fixes_the_map_but_not_the_choices():
    runs = [City(city_seed=3, rng=rng) for rng in (1, 2)]
    for city in runs:
        city.run_for(10)
    for first, second in zip(runs[0].place_list, runs[1].place_list, strict=True):
        assert first.cell.coordinate == second.cell.coordinate
    for first, second in zip(runs[0].people, runs[1].people, strict=True):
        assert first.home.coordinate == second.home.coordinate
    assert [p.visits for p in runs[0].place_list] != [
        p.visits for p in runs[1].place_list
    ]


def test_people_without_habit_or_copying_prefer_close_places():
    city = City(copying=0, habit=0, rng=1)
    city.run_for(50)
    for person in list(city.people)[:20]:
        average = sum(map(person.distance_to, person.history)) / len(person.history)
        anywhere = sum(map(person.distance_to, city.place_list)) / len(city.place_list)
        assert average < anywhere


def test_copying_makes_a_few_places_take_over():
    shares = []
    for copying in (0, 2):
        city = City(copying=copying, city_seed=1, rng=1)
        city.run_for(50)
        shares.append(city.top_share())
    assert shares[1] > 2 * shares[0]


def test_people_with_full_habit_never_change_place():
    city = City(habit=1, rng=1)
    city.run_for(20)
    assert all(len(set(person.history)) == 1 for person in city.people)


def test_top_share_is_the_share_of_the_busiest_places():
    city = City(n_people=1, n_places=4, rng=1)
    assert city.top_share() == 0
    for place, visits in zip(city.place_list, (5, 1, 3, 1), strict=True):
        place.visits = visits
    assert city.top_share(1) == 0.5
    assert city.top_share(2) == 0.8
