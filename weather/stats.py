RAIN_THRESHOLD = 1.0  # мм осадков, начиная с которых день считается дождливым


def _values(rows, key):
    return [r[key] for r in rows if r.get(key) is not None]


def mean_temp(row):
    if row.get("temp_max") is None or row.get("temp_min") is None:
        return None
    return (row["temp_max"] + row["temp_min"]) / 2


def city_stats(city_name, rows):
    """Считает сводку по одному городу. Пропуски (None) в данных не учитываются."""
    means = [(r["date"], mean_temp(r)) for r in rows if mean_temp(r) is not None]
    highs = _values(rows, "temp_max")
    lows = _values(rows, "temp_min")
    rain = _values(rows, "precipitation")
    wind = _values(rows, "wind_max")

    stats = {
        "city": city_name,
        "days": len(rows),
        "avg_temp": round(sum(t for _, t in means) / len(means), 1) if means else None,
        "max_temp": max(highs) if highs else None,
        "min_temp": min(lows) if lows else None,
        "total_precipitation": round(sum(rain), 1) if rain else None,
        "rainy_days": sum(1 for x in rain if x >= RAIN_THRESHOLD),
        "max_wind": max(wind) if wind else None,
        "warmest_day": max(means, key=lambda x: x[1])[0] if means else None,
        "coldest_day": min(means, key=lambda x: x[1])[0] if means else None,
    }
    return stats


def group_by_city(rows):
    groups = {}
    for row in rows:
        groups.setdefault(row["city"], []).append(row)
    return groups


def all_stats(rows):
    return [city_stats(name, city_rows) for name, city_rows in group_by_city(rows).items()]
