import csv
import json

from weather.report import build_report, render_html, stats_to_markdown
from weather.stats import all_stats


def test_build_report_creates_files(tmp_path, rows):
    stats = all_stats(rows)
    files = build_report(rows, stats, tmp_path / "out", "p", "now", errors=["C: ошибка"])

    assert files == [
        "index.html",
        "precipitation.png",
        "stats.json",
        "summary.md",
        "temperature.png",
        "weather.csv",
    ]

    with open(tmp_path / "out" / "weather.csv", encoding="utf-8") as f:
        assert len(list(csv.DictReader(f))) == len(rows)

    data = json.loads((tmp_path / "out" / "stats.json").read_text(encoding="utf-8"))
    assert data["cities"][0]["city"] == "A"
    assert data["errors"] == ["C: ошибка"]

    # картинки не пустые
    assert (tmp_path / "out" / "temperature.png").stat().st_size > 1000


def test_html_escapes_city_name():
    stats = [
        {
            "city": "<b>X</b>",
            "avg_temp": 1,
            "max_temp": 2,
            "min_temp": 0,
            "total_precipitation": None,
            "rainy_days": 0,
            "max_wind": 3,
            "warmest_day": "d",
            "coldest_day": "d",
        }
    ]
    page = render_html(stats, "p", "now")
    assert "&lt;b&gt;X&lt;/b&gt;" in page
    assert "<b>X</b>" not in page
    assert "—" in page  # None показывается прочерком


def test_markdown_table(rows):
    md = stats_to_markdown(all_stats(rows), "период")
    lines = md.strip().splitlines()
    assert lines[0] == "## Погода: период"
    assert lines[-1].startswith("| B |")
