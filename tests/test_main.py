import json

import pytest

from weather.main import collect, main, parse_args


def test_offline_run(tmp_path):
    out = tmp_path / "out"
    code = main(["--sample", "data/sample_responses.json", "--out", str(out)])
    assert code == 0
    assert (out / "index.html").exists()
    stats = json.loads((out / "stats.json").read_text(encoding="utf-8"))
    assert len(stats["cities"]) == 5
    assert stats["errors"] == []


def test_city_missing_in_sample(response):
    cities = [{"name": "A"}, {"name": "B"}]
    rows, errors = collect(cities, 7, 3, sample={"A": response})
    assert len(rows) == 3
    assert len(errors) == 1 and errors[0].startswith("B")


def test_no_data_returns_error(tmp_path):
    sample = tmp_path / "empty.json"
    sample.write_text("{}", encoding="utf-8")
    assert main(["--sample", str(sample), "--out", str(tmp_path / "o")]) == 1


@pytest.mark.parametrize("arg", [["--past-days", "100"], ["--forecast-days", "0"]])
def test_bad_args(arg):
    with pytest.raises(SystemExit):
        parse_args(arg)
