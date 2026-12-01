"""Сохраняет реальные ответы Open-Meteo в data/sample_responses.json.

Этот файл используется в тестах и для запуска без интернета:
    python scripts/make_sample.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from weather.config import load_cities  # noqa: E402
from weather.fetcher import fetch_city  # noqa: E402


def main():
    sample = {}
    for city in load_cities("cities.json"):
        data = fetch_city(city, past_days=5, forecast_days=2)
        sample[city["name"]] = {"daily": data["daily"]}
        print(f"{city['name']}: {len(data['daily']['time'])} дней")

    path = Path("data/sample_responses.json")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(sample, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Сохранено в {path}")


if __name__ == "__main__":
    main()
