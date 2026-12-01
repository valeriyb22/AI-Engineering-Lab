import pytest


def make_response(dates, tmax, tmin, rain, wind):
    return {
        "latitude": 56.84,
        "longitude": 60.61,
        "daily": {
            "time": dates,
            "temperature_2m_max": tmax,
            "temperature_2m_min": tmin,
            "precipitation_sum": rain,
            "wind_speed_10m_max": wind,
        },
    }


@pytest.fixture
def response():
    return make_response(
        ["2026-11-28", "2026-11-29", "2026-11-30"],
        [-2.0, 1.0, -6.0],
        [-8.0, -3.0, -12.0],
        [0.0, 2.5, 1.0],
        [10.1, 18.4, 7.2],
    )


@pytest.fixture
def rows():
    return [
        {
            "city": "A",
            "date": "2026-11-28",
            "temp_max": -2.0,
            "temp_min": -8.0,
            "precipitation": 0.0,
            "wind_max": 10.1,
        },
        {
            "city": "A",
            "date": "2026-11-29",
            "temp_max": 1.0,
            "temp_min": -3.0,
            "precipitation": 2.5,
            "wind_max": 18.4,
        },
        {
            "city": "B",
            "date": "2026-11-28",
            "temp_max": 12.0,
            "temp_min": 6.0,
            "precipitation": 5.0,
            "wind_max": 20.0,
        },
    ]
