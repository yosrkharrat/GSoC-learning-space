"""Run with: python -m pytest models/crowded_city"""

import app
import solara


def test_the_page_opens():
    _, page = solara.render(app.page, handle_error=False)
    page.close()


def test_the_charts_can_be_drawn_on_any_day():
    city = app.create_model(rng=1)
    for day in (0, 1, 5):
        city.run_until(day)
        for chart in (app.PeoplePerHour, app.FirstChoiceFull):
            _, drawn = solara.render(chart(city), handle_error=False)
            drawn.close()
