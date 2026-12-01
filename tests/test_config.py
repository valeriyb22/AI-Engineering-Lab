import json

import pytest

from weather.config import load_cities


def write(tmp_path, data):
    path = tmp_path / "cities.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def test_load_real_config():
    cities = load_cities("cities.json")
    assert len(cities) >= 3
    assert all("name" in c for c in cities)


def test_missing_field(tmp_path):
    with pytest.raises(ValueError):
        load_cities(write(tmp_path, [{"name": "X", "latitude": 1}]))


def test_bad_coordinates(tmp_path):
    with pytest.raises(ValueError):
        load_cities(write(tmp_path, [{"name": "X", "latitude": 100, "longitude": 0}]))


def test_empty_list(tmp_path):
    with pytest.raises(ValueError):
        load_cities(write(tmp_path, []))
