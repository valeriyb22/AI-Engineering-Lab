import time

import requests

API_URL = "https://api.open-meteo.com/v1/forecast"

DAILY_FIELDS = {
    "temperature_2m_max": "temp_max",
    "temperature_2m_min": "temp_min",
    "precipitation_sum": "precipitation",
    "wind_speed_10m_max": "wind_max",
}


def build_params(city, past_days, forecast_days):
    return {
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "daily": ",".join(DAILY_FIELDS),
        "timezone": "auto",
        "past_days": past_days,
        "forecast_days": forecast_days,
    }


def fetch_city(city, past_days=7, forecast_days=3, retries=3, timeout=20):
    """Запрашивает дневную погоду для одного города. Делает несколько попыток при ошибке сети."""
    params = build_params(city, past_days, forecast_days)
    last_error = None

    for attempt in range(1, retries + 1):
        try:
            response = requests.get(API_URL, params=params, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            last_error = e
            print(f"  попытка {attempt}/{retries} для {city['name']} не удалась: {e}")
            if attempt < retries:
                time.sleep(2 * attempt)

    raise RuntimeError(f"Не удалось получить данные для {city['name']}") from last_error


def parse_daily(city_name, data):
    """Превращает ответ API в список строк: одна строка = один день."""
    daily = data.get("daily")
    if not daily or "time" not in daily:
        raise ValueError(f"В ответе для {city_name} нет блока daily")

    days = daily["time"]
    for field in DAILY_FIELDS:
        if len(daily.get(field, [])) != len(days):
            raise ValueError(f"Поле {field} для {city_name} не совпадает по длине с датами")

    rows = []
    for i, day in enumerate(days):
        row = {"city": city_name, "date": day}
        for api_field, name in DAILY_FIELDS.items():
            row[name] = daily[api_field][i]
        rows.append(row)
    return rows
