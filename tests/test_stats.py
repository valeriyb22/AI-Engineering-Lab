from weather.stats import all_stats, city_stats, mean_temp


def test_mean_temp():
    assert mean_temp({"temp_max": 4.0, "temp_min": -2.0}) == 1.0
    assert mean_temp({"temp_max": None, "temp_min": -2.0}) is None


def test_city_stats(rows):
    s = city_stats("A", rows[:2])
    assert s["days"] == 2
    assert s["avg_temp"] == -3.0  # (-5 + -1) / 2
    assert s["max_temp"] == 1.0
    assert s["min_temp"] == -8.0
    assert s["total_precipitation"] == 2.5
    assert s["rainy_days"] == 1
    assert s["max_wind"] == 18.4
    assert s["warmest_day"] == "2026-11-29"
    assert s["coldest_day"] == "2026-11-28"


def test_missing_values_are_skipped():
    rows = [
        {"date": "d1", "temp_max": None, "temp_min": None, "precipitation": None,
         "wind_max": None},
        {"date": "d2", "temp_max": 10.0, "temp_min": 0.0, "precipitation": 0.2,
         "wind_max": 5.0},
    ]
    s = city_stats("X", rows)
    assert s["avg_temp"] == 5.0
    assert s["rainy_days"] == 0
    assert s["warmest_day"] == "d2"


def test_all_missing():
    rows = [{"date": "d1", "temp_max": None, "temp_min": None, "precipitation": None,
             "wind_max": None}]
    s = city_stats("X", rows)
    assert s["avg_temp"] is None
    assert s["total_precipitation"] is None
    assert s["warmest_day"] is None


def test_all_stats_keeps_city_order(rows):
    result = all_stats(rows)
    assert [s["city"] for s in result] == ["A", "B"]
    assert result[1]["avg_temp"] == 9.0
