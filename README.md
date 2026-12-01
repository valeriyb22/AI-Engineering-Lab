# Weather Collector

Небольшой проект на Python, который собирает погоду по нескольким городам из бесплатного API [Open-Meteo](https://open-meteo.com/) (ключ не нужен), считает по ним статистику и строит HTML-отчёт с графиками.

Отчёт обновляется автоматически через GitHub Actions и публикуется на GitHub Pages:
**https://valeriyb22.github.io/AI-Engineering-Lab/**

## Какую задачу решает

Хочется быстро сравнить погоду в нескольких городах за последние дни и на ближайший прогноз, не открывая кучу сайтов. Пользователь получает:

- `weather.csv` — данные по дням (макс/мин температура, осадки, ветер);
- `stats.json` — сводку по каждому городу: средняя температура, минимум, максимум, сумма осадков, число дней с осадками, максимальный ветер, самый тёплый и самый холодный день;
- `temperature.png`, `precipitation.png` — графики;
- `index.html` — готовый отчёт со всем вышеперечисленным;
- `summary.md` — та же таблица в Markdown (показывается в summary запуска CI).

Список городов лежит в [`cities.json`](cities.json), его можно менять.

## Структура

```
weather/
  config.py    - чтение и проверка списка городов
  fetcher.py   - запрос к Open-Meteo (с повторами) и разбор ответа
  stats.py     - подсчёт статистики
  report.py    - CSV, JSON, графики, HTML и Markdown
  main.py      - CLI: собирает всё вместе
tests/         - тесты pytest (сеть не нужна, запросы подменяются mock)
data/sample_responses.json - сохранённые ответы API для тестов и офлайн-запуска
scripts/make_sample.py     - обновление sample-файла
.github/workflows/
  01-quality.yml - Quality CI
  02-project.yml - Project CI
```

## Запуск

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt

# сбор реальных данных (нужен интернет)
python -m weather --past-days 7 --forecast-days 3 --out output

# без интернета, на сохранённых данных
python -m weather --sample data/sample_responses.json --out output
```

После запуска открыть `output/index.html` в браузере.

Параметры:

| Параметр | По умолчанию | Описание |
|---|---|---|
| `--cities` | `cities.json` | файл со списком городов |
| `--past-days` | 7 | сколько прошедших дней взять (0–92) |
| `--forecast-days` | 3 | дней прогноза (1–16) |
| `--out` | `output` | папка для результатов |
| `--sample` | — | JSON с ответами API вместо реальных запросов |

Если по какому-то городу данные не пришли, сбор продолжается по остальным, а ошибка попадает в отчёт. Если не удалось получить ни одного города — программа завершается с кодом 1.

Проверки локально:

```bash
ruff check .
ruff format --check .
pytest --cov=weather
```

## CI/CD

### Quality CI — [`01-quality.yml`](.github/workflows/01-quality.yml)

Запускается на каждый push и pull request. Шаги:

1. **ruff check** — линтер: ошибки, неиспользуемые импорты, потенциальные баги (правила E, F, W, I, B, UP).
2. **ruff format --check** — проверка единого форматирования, в логе выводится diff.
3. **pytest + coverage** — модульные тесты на чтение конфига, разбор ответа API, повторы запросов, статистику, генерацию отчёта и CLI. Покрытие должно быть не ниже 85%, иначе шаг падает.
4. **Smoke-тест** — приложение запускается целиком на `data/sample_responses.json`, затем проверяется, что все файлы отчёта созданы и не пустые, а в `stats.json` нет ошибок.

Любая упавшая команда делает весь workflow красным, ничего не скрывается. Отчёты `test-results.xml` и `coverage.xml` сохраняются как артефакт `quality-reports`.

### Project CI — [`02-project.yml`](.github/workflows/02-project.yml)

Делает основную работу проекта: собирает свежую погоду из Open-Meteo и публикует отчёт.

- Запуск: вручную (Actions → Project CI → Run workflow, можно задать число дней), по расписанию каждый день в 03:00 UTC и при изменении кода в `main`.
- Job `collect`: запускает `python -m weather`, выводит таблицу со статистикой в summary запуска, сохраняет папку `output/` как артефакт **`weather-report`** (хранится 30 дней).
- Job `deploy`: публикует тот же отчёт на GitHub Pages.

Где смотреть результат:
- страница отчёта: https://valeriyb22.github.io/AI-Engineering-Lab/ (внизу указано время генерации, оно совпадает со временем запуска);
- на странице любого запуска Project CI — таблица в Summary и артефакт `weather-report`.

## Что сделано в рамках задания

Проект написан с нуля для этого задания: сбор данных из API, обработка пропусков, статистика, отчёт, тесты и оба workflow. Подробная навигация для проверки — в [SUBMISSION.md](SUBMISSION.md), использованные модели ИИ — в [AI_MODELS.md](AI_MODELS.md).
