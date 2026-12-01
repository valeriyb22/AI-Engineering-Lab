import csv
import html
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # без окна, чтобы работало на сервере CI
import matplotlib.pyplot as plt  # noqa: E402

from weather.stats import group_by_city, mean_temp  # noqa: E402

CSV_FIELDS = ["city", "date", "temp_max", "temp_min", "precipitation", "wind_max"]

STATS_COLUMNS = [
    ("city", "Город"),
    ("avg_temp", "Средняя t, °C"),
    ("max_temp", "Макс t, °C"),
    ("min_temp", "Мин t, °C"),
    ("total_precipitation", "Осадки, мм"),
    ("rainy_days", "Дней с осадками"),
    ("max_wind", "Макс ветер, км/ч"),
    ("warmest_day", "Самый тёплый день"),
    ("coldest_day", "Самый холодный день"),
]


def save_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def save_json(data, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def temperature_chart(rows, path):
    fig, ax = plt.subplots(figsize=(10, 5))
    for city, city_rows in group_by_city(rows).items():
        points = [(r["date"], mean_temp(r)) for r in city_rows if mean_temp(r) is not None]
        if points:
            ax.plot([p[0] for p in points], [p[1] for p in points], marker="o", label=city)
    ax.set_title("Средняя дневная температура")
    ax.set_ylabel("°C")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def precipitation_chart(stats, path):
    names = [s["city"] for s in stats]
    values = [s["total_precipitation"] or 0 for s in stats]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(names, values, color="steelblue")
    ax.set_title("Сумма осадков за период")
    ax.set_ylabel("мм")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def _cell(value):
    return "—" if value is None else str(value)


def stats_to_markdown(stats, period):
    lines = [f"## Погода: {period}", ""]
    lines.append("| " + " | ".join(title for _, title in STATS_COLUMNS) + " |")
    lines.append("|" + "---|" * len(STATS_COLUMNS))
    for s in stats:
        lines.append("| " + " | ".join(_cell(s[key]) for key, _ in STATS_COLUMNS) + " |")
    return "\n".join(lines) + "\n"


def render_html(stats, period, generated_at, errors=None):
    header = "".join(f"<th>{html.escape(title)}</th>" for _, title in STATS_COLUMNS)
    body = ""
    for s in stats:
        cells = "".join(f"<td>{html.escape(_cell(s[key]))}</td>" for key, _ in STATS_COLUMNS)
        body += f"<tr>{cells}</tr>\n"

    errors_block = ""
    if errors:
        items = "".join(f"<li>{html.escape(e)}</li>" for e in errors)
        errors_block = f"<h2>Ошибки сбора</h2><ul>{items}</ul>"

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Weather Collector — отчёт</title>
<style>
body {{ font-family: Arial, sans-serif; max-width: 1100px; margin: 20px auto; padding: 0 10px; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #ccc; padding: 6px; text-align: center; }}
th {{ background: #eef; }}
img {{ max-width: 100%; }}
</style>
</head>
<body>
<h1>Отчёт о погоде</h1>
<p>Период: {html.escape(period)}<br>Сформирован: {html.escape(generated_at)}</p>
<table>
<tr>{header}</tr>
{body}</table>
{errors_block}
<h2>Температура</h2>
<img src="temperature.png" alt="График температуры">
<h2>Осадки</h2>
<img src="precipitation.png" alt="График осадков">
<p>Данные: <a href="https://open-meteo.com/">Open-Meteo</a>.
Сырые данные: <a href="weather.csv">weather.csv</a>, <a href="stats.json">stats.json</a></p>
</body>
</html>
"""


def build_report(rows, stats, out_dir, period, generated_at, errors=None):
    """Сохраняет все файлы отчёта в папку out_dir и возвращает список созданных файлов."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    save_csv(rows, out / "weather.csv")
    save_json(
        {"period": period, "generated_at": generated_at, "cities": stats, "errors": errors or []},
        out / "stats.json",
    )
    temperature_chart(rows, out / "temperature.png")
    precipitation_chart(stats, out / "precipitation.png")
    (out / "index.html").write_text(
        render_html(stats, period, generated_at, errors), encoding="utf-8"
    )
    (out / "summary.md").write_text(stats_to_markdown(stats, period), encoding="utf-8")

    return sorted(p.name for p in out.iterdir())
