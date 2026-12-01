import argparse
import json
import sys
from datetime import datetime, timezone

from weather.config import load_cities
from weather.fetcher import fetch_city, parse_daily
from weather.report import build_report
from weather.stats import all_stats


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Сбор погоды по городам и отчёт")
    parser.add_argument("--cities", default="cities.json", help="JSON со списком городов")
    parser.add_argument("--past-days", type=int, default=7, help="сколько прошедших дней (0-92)")
    parser.add_argument("--forecast-days", type=int, default=3, help="дней прогноза (1-16)")
    parser.add_argument("--out", default="output", help="папка для отчёта")
    parser.add_argument(
        "--sample", help="JSON с сохранёнными ответами API, чтобы работать без интернета"
    )
    args = parser.parse_args(argv)

    if not 0 <= args.past_days <= 92:
        parser.error("--past-days должен быть от 0 до 92")
    if not 1 <= args.forecast_days <= 16:
        parser.error("--forecast-days должен быть от 1 до 16")
    return args


def collect(cities, past_days, forecast_days, sample=None):
    """Собирает строки по всем городам. Ошибки по отдельным городам не роняют весь сбор."""
    rows, errors = [], []
    for city in cities:
        print(f"Город: {city['name']}")
        try:
            if sample is not None:
                data = sample[city["name"]]
            else:
                data = fetch_city(city, past_days, forecast_days)
            city_rows = parse_daily(city["name"], data)
            rows.extend(city_rows)
            print(f"  получено дней: {len(city_rows)}")
        except (KeyError, ValueError, RuntimeError) as e:
            msg = f"{city['name']}: {e}"
            print(f"  ОШИБКА {msg}")
            errors.append(msg)
    return rows, errors


def main(argv=None):
    args = parse_args(argv)
    cities = load_cities(args.cities)

    sample = None
    if args.sample:
        with open(args.sample, encoding="utf-8") as f:
            sample = json.load(f)
        print(f"Режим без сети, данные из {args.sample}")

    rows, errors = collect(cities, args.past_days, args.forecast_days, sample)
    if not rows:
        print("Не удалось получить данные ни для одного города")
        return 1

    dates = sorted(r["date"] for r in rows)
    period = f"{dates[0]} — {dates[-1]}"
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    stats = all_stats(rows)
    files = build_report(rows, stats, args.out, period, generated_at, errors)

    print(f"Период: {period}, строк: {len(rows)}, городов: {len(stats)}")
    print(f"Файлы в {args.out}: {', '.join(files)}")
    if errors:
        print(f"Ошибок: {len(errors)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
