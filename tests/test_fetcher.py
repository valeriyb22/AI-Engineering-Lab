from unittest.mock import Mock, patch

import pytest
import requests

from weather.fetcher import build_params, fetch_city, parse_daily

CITY = {"name": "Екатеринбург", "latitude": 56.84, "longitude": 60.61}


def test_build_params():
    params = build_params(CITY, 5, 2)
    assert params["latitude"] == 56.84
    assert params["past_days"] == 5
    assert params["forecast_days"] == 2
    assert "temperature_2m_max" in params["daily"]


def test_parse_daily(response):
    rows = parse_daily("Екатеринбург", response)
    assert len(rows) == 3
    assert rows[1] == {
        "city": "Екатеринбург",
        "date": "2026-11-29",
        "temp_max": 1.0,
        "temp_min": -3.0,
        "precipitation": 2.5,
        "wind_max": 18.4,
    }


def test_parse_without_daily():
    with pytest.raises(ValueError):
        parse_daily("X", {"error": True})


def test_parse_length_mismatch(response):
    response["daily"]["precipitation_sum"] = [1.0]
    with pytest.raises(ValueError):
        parse_daily("X", response)


@patch("weather.fetcher.requests.get")
def test_fetch_ok(mock_get, response):
    mock_get.return_value = Mock(json=Mock(return_value=response), raise_for_status=Mock())
    assert fetch_city(CITY) == response
    assert mock_get.call_count == 1


@patch("weather.fetcher.time.sleep")
@patch("weather.fetcher.requests.get")
def test_fetch_retries_then_fails(mock_get, mock_sleep):
    mock_get.side_effect = requests.ConnectionError("нет сети")
    with pytest.raises(RuntimeError):
        fetch_city(CITY, retries=3)
    assert mock_get.call_count == 3


@patch("weather.fetcher.time.sleep")
@patch("weather.fetcher.requests.get")
def test_fetch_retry_success(mock_get, mock_sleep, response):
    ok = Mock(json=Mock(return_value=response), raise_for_status=Mock())
    mock_get.side_effect = [requests.Timeout("долго"), ok]
    assert fetch_city(CITY) == response
