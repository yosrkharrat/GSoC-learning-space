"""Run with: python -m pytest models/crowded_city"""

import pytest
from model import City


def small_city(**settings):
    """Return a city with one person, whose places all have one seat."""
    return City(n_people=1, n_places=5, seats=1, city_seed=1, rng=1, **settings)


def fill(place):
    """Take every seat of a place."""
    place.guests = place.seats


# --- Seats ---


def test_everyone_gets_a_seat_when_there_are_enough():
    city = City(n_people=50, seats=50, rng=1)
    city.run_for(5)
    assert sum(place.visits for place in city.place_list) == 50 * 5
    assert city.turned_away == 0


def test_a_place_is_full_when_every_seat_is_taken():
    place = small_city().place_list[0]
    assert place.has_room()
    fill(place)
    assert not place.has_room()


def test_seats_are_free_again_every_hour():
    city = City(n_people=2, n_places=1, seats=1, hours=2, rng=1)
    for hour, person in enumerate(city.people):
        person.hour = hour
    city.run_for(2)
    assert city.place_list[0].visits == 4


def test_places_count_who_got_a_seat_and_who_did_not():
    city = City(n_people=30, n_places=1, seats=1, hours=1, rng=1)
    place = city.place_list[0]
    for day in (1, 2):
        city.run_until(day)
        assert (place.seated_today, place.turned_away_today) == (1, 29)
        assert city.turned_away == 29
        assert city.full_shares == [29 / 30] * day


# --- What people do when a place is full ---


@pytest.fixture
def full_place_and_person():
    """Return a function that makes a person find a place full."""

    def make(hour=3, neighbour_full=False, **settings):
        city = small_city(**settings)
        person = next(iter(city.people))
        person.hour = hour
        place = city.place_list[0]
        fill(place)
        neighbour = city.closest_other(place)
        if neighbour_full:
            fill(neighbour)
        person.find_full(place)
        return person, place, neighbour

    return make


@pytest.mark.parametrize("try_nearby", [0, 1])
def test_rule_1_i_like_the_full_place_more(full_place_and_person, try_nearby):
    person, place, _ = full_place_and_person(try_nearby=try_nearby)
    assert person.history.count(place) == 1
    assert place.visits == 0  # liking a place doesn't give me a seat
    person.find_full(place)
    assert person.history.count(place) == 2


@pytest.mark.parametrize("try_nearby", [0, 1])
def test_rule_2_i_come_one_hour_earlier(full_place_and_person, try_nearby):
    person, _, _ = full_place_and_person(hour=3, try_nearby=try_nearby)
    assert person.hour == 2


def test_rule_2_i_never_come_before_opening(full_place_and_person):
    person, _, _ = full_place_and_person(hour=0)
    assert person.hour == 0


def test_rule_3_i_go_to_the_closest_other_place(full_place_and_person):
    person, _, neighbour = full_place_and_person(try_nearby=1)
    assert neighbour.visits == 1
    assert person.cell is neighbour.cell
    assert person.history.count(neighbour) == 1
    assert neighbour.guests == 1


def test_rule_3_is_a_matter_of_chance():
    second_tries = 0
    for seed in range(200):
        city = City(n_people=1, n_places=5, try_nearby=0.5, city_seed=1, rng=seed)
        place = city.place_list[0]
        next(iter(city.people)).find_full(place)
        second_tries += city.closest_other(place).visits
    assert 70 < second_tries < 130


def test_rule_4_i_go_home_if_i_do_not_try_nearby(full_place_and_person):
    person, _, neighbour = full_place_and_person(try_nearby=0)
    assert neighbour.visits == 0
    assert person.cell is person.home


def test_rule_4_i_go_home_if_the_second_place_is_full_too(full_place_and_person):
    _, place, neighbour = full_place_and_person(try_nearby=1, neighbour_full=True)
    assert neighbour.visits == 0
    assert place.visits == 0


@pytest.mark.parametrize(("drift_back", "expected"), [(0, 1), (1, 3)])
def test_early_people_only_come_later_again_if_they_drift_back(drift_back, expected):
    city = City(n_people=1, drift_back=drift_back, rng=1)
    person = next(iter(city.people))
    person.preferred_hour, person.hour = 3, 1
    city.run_for(10)
    assert person.hour == expected


@pytest.mark.parametrize("drift_back", [0, 0.5])
def test_nobody_gets_two_seats_in_a_day(drift_back):
    city = City(try_nearby=1, drift_back=drift_back, copying=2, city_seed=1, rng=1)
    for day in range(1, 31):
        city.run_until(day)
        visits = sum(place.visits for place in city.place_list)
        assert visits <= len(city.people) * day
