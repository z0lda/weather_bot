import requests
from datetime import datetime, timedelta, timezone
from config import WEATHER_API_KEY


def get_weather(city: str) -> dict:
    """
    Получает прогноз погоды для запрашиваемого города
    Args:
     city: Название города

    :returns
     Словарь с ключами 'readable_text' (отформатированная штука)
      и 'recommendation_input' (данные для clothing advisor),
      ну или {error: инфа о ошибке}, если что-то не так.
    """
    # Запрос к API-прогнозу погоды по городу
    url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={WEATHER_API_KEY}&units=metric&lang=ru"
    try:
        response = requests.get(url)
        response.raise_for_status()  # Проверяем тут на HTTP ошибочки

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

    data = response.json()  # получение ответа от API

    # Текущий прогноз (ближайшая временная метка)
    current_forecast = data["list"][0]
    temp_now = current_forecast["main"]["temp"]
    feels_like_now = current_forecast["main"]["feels_like"]
    humidity_now = current_forecast["main"]["humidity"]
    weather_description_now = current_forecast["weather"][0]["description"].capitalize()
    weather_id_now = current_forecast["weather"][0]["id"]
    wind_speed_now = current_forecast["wind"]["speed"]

    # Время восхода и заката (в UTC!)
    sunrise_timestamp = data["city"]["sunrise"]
    sunset_timestamp = data["city"]["sunset"]

    # Получаем часовой пояс города
    city_offset_seconds = data["city"]["timezone"]
    city_timezone = timezone(timedelta(seconds=city_offset_seconds))

    # Тут запарно: конвертируем UTC timestamp в datetime обьект
    # После этого: тихонечко без суеты конвертируем в локальное время
    sunrise_local_dt = datetime.fromtimestamp(sunrise_timestamp, tz=timezone.utc).astimezone(city_timezone)
    sunrise_local_str = sunrise_local_dt.strftime('%H:%M')

    sunset_local_dt = datetime.fromtimestamp(sunset_timestamp, tz=timezone.utc).astimezone(city_timezone)
    sunset_local_str = sunset_local_dt.strftime('%H:%M')

    # Определяем текущую дату в городе! епта с учётом локал. времени
    # current_forecast["dt"] - это у нас типо дата в UTC
    current_event_utc_dt = datetime.fromtimestamp(current_forecast["dt"], tz=timezone.utc)
    current_event_local_dt = current_event_utc_dt.astimezone(city_timezone)
    today_local_date = current_event_local_dt.date()  # Дата в городе

    # Определяем наконец прогноз (учит. локал. время)
    today_forecasts = []
    for item in data["list"]:
        item_utc_dt = datetime.fromtimestamp(item["dt"], tz=timezone.utc)
        item_local_dt = item_utc_dt.astimezone(city_timezone)
        if item_local_dt.date() == today_local_date:
            today_forecasts.append(item)

    temp_min_today = min(f_item["main"]["temp_min"] for f_item in today_forecasts) \
        if today_forecasts else temp_now
    temp_max_today = max(f_item["main"]["temp_max"] for f_item in today_forecasts) \
        if today_forecasts else temp_now

    # Составленье прогноза на ближайшие дни (помогите я устал)
    daily_forecasts_str_list = []
    processed_local_dates = {today_local_date}

    for forecast_item in data["list"]:
        item_utc_dt = datetime.fromtimestamp(forecast_item["dt"], tz=timezone.utc)
        item_local_dt = item_utc_dt.astimezone(city_timezone)
        item_local_date_obj = item_local_dt.date()  # датааааафывфвы

        if item_local_date_obj not in processed_local_dates and len(daily_forecasts_str_list) < 3:
            # Занимаемся собирательством прогноза
            forecasts_for_this_local_day = []
            for day_item_check in data["list"]:
                check_utc_dt = datetime.fromtimestamp(day_item_check["dt"], tz=timezone.utc)
                check_local_dt = check_utc_dt.astimezone(city_timezone)
                if check_local_dt.date() == item_local_date_obj:
                    forecasts_for_this_local_day.append(day_item_check)

            if not forecasts_for_this_local_day:
                continue

            # Минимальная, максимальная температура за день
            min_temp_day = min(d_item["main"]["temp_min"] for d_item in forecasts_for_this_local_day)
            max_temp_day = max(d_item["main"]["temp_max"] for d_item in forecasts_for_this_local_day)

            # Для описания погоды днем, берем прогноз примерно из середины дня
            midday_forecast_item = forecasts_for_this_local_day[len(forecasts_for_this_local_day) // 2]
            weather_desc_day = midday_forecast_item["weather"][0]["description"].capitalize()

            # Расчёт дней
            days_diff = (item_local_date_obj - today_local_date).days
            if days_diff == 1:
                day_label = "Завтра"
            elif days_diff == 2:
                day_label = "Послезавтра"
            else:
                day_label = f"Через {days_diff} дня"

            # "приготовле (я не помню что я хотел тут написать, поэтому оставлю так)
            day_str_formatted = (f"{day_label} ({item_local_date_obj.strftime('%d.%m')}): "
                                 f"{min_temp_day:.0f}°C / {max_temp_day:.0f}°C, {weather_desc_day}")
            daily_forecasts_str_list.append(day_str_formatted)
            processed_local_dates.add(item_local_date_obj)

        # Составление читабельного текста
        readable_output = (
            f"📍 **Погода в г. {data['city']['name']}**\n\n"
            f"🌡 **Сейчас:** {temp_now:.0f}°C (ощущается как {feels_like_now:.0f}°C)\n"
            f"📜 Состояние: {weather_description_now}\n"
            f"💨 Ветер: {wind_speed_now:.1f} м/с\n"
            f"💧 Влажность: {humidity_now}%\n"
            f"🌅 Восход: {sunrise_local_str}\n"  
            f"🌇 Закат: {sunset_local_str}\n\n"  
            f"☀️ **Сегодня ({today_local_date.strftime('%d.%m')})**:\n"
            f"  🔺 Макс: {temp_max_today:.0f}°C\n"
            f"  🔻 Мин: {temp_min_today:.0f}°C\n"
        )

        if daily_forecasts_str_list:
            readable_output += "\n🔮 **Прогноз на ближайшие дни:**\n" + "\n".join(daily_forecasts_str_list)

        recommendation_data = {
            "temp_feels_like": feels_like_now,
            "weather_id": weather_id_now,
            "wind_speed": wind_speed_now,
            "humidity": humidity_now,
        }

        return {
            "readable_text": readable_output,
            "recommendation_input": recommendation_data
        }
