# SUBMISSION — навигация для преподавателя

## Репозиторий

https://github.com/valeriyb22/AI-Engineering-Lab (платформа: GitHub)

## Суть проекта и новый вклад

**Weather Collector** — сбор погоды по 5 городам из API Open-Meteo, подсчёт статистики (средняя/мин/макс температура, осадки, дни с осадками, ветер, самый тёплый и холодный день) и HTML-отчёт с графиками. Проект новый, написан для этого задания. Подробнее — в [README.md](README.md).

## Quality CI

- Workflow: [`.github/workflows/01-quality.yml`](.github/workflows/01-quality.yml)
- Все запуски: https://github.com/valeriyb22/AI-Engineering-Lab/actions/workflows/01-quality.yml
- Проверки: `ruff check` (линтер), `ruff format --check` (форматирование), `pytest` с покрытием не ниже 85%, smoke-запуск приложения на сохранённых данных с проверкой всех выходных файлов.
- Где в журнале видно результаты: в job `quality` каждый шаг подписан (`Lint: ruff check`, `Format: ruff format --check`, `Tests: pytest + coverage >= 85%`, `Smoke: запуск приложения на сохранённых данных`), в шаге `Install dependencies` печатается SHA коммита и версии инструментов, а `test-results.xml` и `coverage.xml` прикладываются артефактом `quality-reports`.
- Успешные запуски: [46687443699](https://github.com/valeriyb22/AI-Engineering-Lab/actions/runs/46687443699) (последний коммит с кодом), [46688123498](https://github.com/valeriyb22/AI-Engineering-Lab/actions/runs/46688123498) (после добавления документации). Актуальный запуск на последнем коммите — верхний на странице [всех запусков](https://github.com/valeriyb22/AI-Engineering-Lab/actions/workflows/01-quality.yml).

### Замечания CI и их исправление

| Запуск | Что нашёл CI | Исправление |
|---|---|---|
| [46684494159](https://github.com/valeriyb22/AI-Engineering-Lab/actions/runs/46684494159) | `ruff format --check`: 3 тестовых файла не соответствуют формату (ручной перенос строк в словарях) | коммит [`b980c4f`](https://github.com/valeriyb22/AI-Engineering-Lab/commit/b980c4fbfd3b313b8aa902c487c42aa77a0d202e) (`format fix`) — файлы отформатированы через `ruff format` |
| [46685473184](https://github.com/valeriyb22/AI-Engineering-Lab/actions/runs/46685473184) | `pytest` упал на этапе сбора тестов (exit code 2): при запуске командой `pytest` пакет `weather` не находился, локально я запускал через `python -m pytest`, поэтому не заметил | коммит [`90560f6`](https://github.com/valeriyb22/AI-Engineering-Lab/commit/90560f654926a9336917078ab26441510e8bec81) (`pytest path`) — в `pyproject.toml` добавлен `pythonpath = ["."]` |
| [46687443699](https://github.com/valeriyb22/AI-Engineering-Lab/actions/runs/46687443699) | все проверки прошли, 24 теста, покрытие 97% | — |

## Project CI

- Workflow: [`.github/workflows/02-project.yml`](.github/workflows/02-project.yml)
- Все запуски: https://github.com/valeriyb22/AI-Engineering-Lab/actions/workflows/02-project.yml
- Что делает: запрашивает в Open-Meteo погоду за последние 7 дней и прогноз на 3 дня по городам из `cities.json`, считает статистику, строит графики и HTML-отчёт, публикует его.
- Запуск: вручную (Run workflow, можно задать число дней), по расписанию раз в сутки и при изменении кода в `main`.
- Успешный запуск: https://github.com/valeriyb22/AI-Engineering-Lab/actions/runs/46687442523

## Результат Project CI

- Опубликованный отчёт (GitHub Pages): https://valeriyb22.github.io/AI-Engineering-Lab/ — в шапке указано время формирования, оно совпадает со временем последнего запуска Project CI.
- Артефакт `weather-report` (index.html, weather.csv, stats.json, графики PNG, summary.md) — внизу страницы запуска, раздел Artifacts.
- Таблица со статистикой — в Summary запуска.

## ИИ

Статус: **ИСПОЛЬЗОВАЛ**, подробности в [AI_MODELS.md](AI_MODELS.md).

## Ограничения

- Данные берутся из открытого API Open-Meteo. Если API недоступен, программа делает 3 попытки на каждый город. Город без данных пропускается и попадает в раздел ошибок отчёта, а если данных нет ни по одному городу, запуск падает.
- Артефакты GitHub хранятся 30 дней, но опубликованная страница обновляется каждый день по расписанию.
