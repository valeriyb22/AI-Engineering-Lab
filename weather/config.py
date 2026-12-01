import json
from pathlib import Path


def load_cities(path):
    """Читает список городов из JSON и проверяет, что у каждого есть имя и координаты."""
    with open(Path(path), encoding="utf-8") as f:
        cities = json.load(f)

    if not isinstance(cities, list) or not cities:
        raise ValueError("Файл с городами должен содержать непустой список")

    for city in cities:
        for key in ("name", "latitude", "longitude"):
            if key not in city:
                raise ValueError(f"У города {city} нет поля '{key}'")
        if not -90 <= city["latitude"] <= 90 or not -180 <= city["longitude"] <= 180:
            raise ValueError(f"Неверные координаты у города {city['name']}")

    return cities
