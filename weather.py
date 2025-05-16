import requests
from datetime import datetime, timedelta
from config import WEATHER_API_KEY


def get_weather(city: str) -> dict:
    # Запрос к API-прогнозу погоды по городу
    url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={WEATHER_API_KEY}&units=metric&lang=ru"
    try:
        response = requests.get(url)
        response.raise_for_status() # Проверяем тут на HTTP ошибочки

    # Обработка возможных исключений
    except requests.exceptions.Timeout:
        return {"error": "Сервер не отвечает. Попробуйте позже."}
    except requests.exceptions.HTTPError as e:
        if response.status_code == 401:
            return {"error": "Неверный или недействительный API ключ."}
        if response.status_code == 404:
            return {"error": f"Город {city} не найден. Попробуйте снова."}
        return {"error": f"Произошла ошибка при получении погоды: {e}."}
    except requests.exceptions.RequestException as e:
        return {"error": f"Сетевая ошибка: {e}. Проверьте подключение"}

    data = response.json()

    # Текущий прогноз (ближайшая временная метка)
    current = data["list"][0]
    temp_now = current["main"]["temp"]
    weather_now = current["weather"][0]["description"].capitalize()

    # Время восхода и заката берётся из блока "city"
    sunrise = datetime.fromtimestamp(data["city"]["sunrise"]).strftime('%H:%M')
    sunset = datetime.fromtimestamp(data["city"]["sunset"]).strftime('%H:%M')

    # Информация о ветре (без преобразования в компасное направление)
    wind_speed = current["wind"]["speed"]

    # Определяем минимальную и максимальную температуру на сегодня
    today = datetime.now().date()
    today_entries = [
        entry for entry in data["list"]
        if datetime.fromtimestamp(entry["dt"]).date() == today
    ]
    if today_entries:
        temps_today = [entry["main"]["temp"] for entry in today_entries]
        temp_min_today = min(temps_today)
        temp_max_today = max(temps_today)
    else:
        temp_min_today = temp_max_today = temp_now

    # Формируем прогноз на 1, 2 и 3 дня вперёд
    forecast = ""
    for i in range(1, 4):
        date_i = today + timedelta(days=i)
        entries = [
            entry for entry in data["list"]
            if datetime.fromtimestamp(entry["dt"]).date() == date_i
        ]
        if entries:
            temps = [entry["main"]["temp"] for entry in entries]
            weather_desc = [entry["weather"][0]["description"] for entry in entries]
            min_temp = min(temps)
            max_temp = max(temps)
            # Наиболее частое описание погоды за день
            weather_day = max(set(weather_desc), key=weather_desc.count)
            forecast += f"\nЧерез {i} день: {min_temp:.1f}°C / {max_temp:.1f}°C, {weather_day}"

    result = (
        f"📍 Погода в {city}:\n\n"
        f"🌡 Сейчас: {temp_now:.1f}°C, {weather_now}\n"
        f"🔺 Максимум / 🔻 Минимум: {temp_max_today:.1f}°C / {temp_min_today:.1f}°C\n"
        f"🌅 Восход: {sunrise}\n"
        f"🌇 Закат: {sunset}\n"
        f"💨 Ветер: {wind_speed:.1f} м/с\n\n"
        f"🔮 Прогноз: {forecast}"
    )
    return result
