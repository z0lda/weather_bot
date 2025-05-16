import json

DATABASE_FILE = "clothing_database.json"


class ClothingAdvisor:
    """
    Класс "Советчика" одежды по погоде
    """
    def __init__(self, db_path=DATABASE_FILE):
        """
        Инициализация всех полей класса (сами почитаете)
        Также, обработка ошибок
        :param db_path:
        """
        try:
            with open(db_path, 'r', encoding='utf-8') as f:
                self.db = json.load(f)
            self.clothing_items = self.db.get("clothing_items", {})
            self.recommendations_rules = self.db.get("recommendations", [])
            self.wind_thresholds = self.db.get("wind_speed_thresholds",
                                               {"wind_moderate_min_mps": 5, "wind_strong_min_mps": 10})
            self.humidity_thresholds = self.db.get("humidity_thresholds",
                                                   {"humidity_high_min_percent": 75})
            if not self.clothing_items or not self.recommendations_rules:
                print(f"Предупреждаю: база данных {db_path} загружена не полностью/пуста")
        except FileNotFoundError:
            print(f"Ошибка: файл базы данных не был найден по пути {db_path}")
            self._set_empty_db()
        except json.JSONDecodeError:
            print(f"Ошибочка: не удалось декодировать JSON из файла {db_path}")
            self._set_empty_db()

    def _set_empty_db(self):
        """Установка пустых значений для аттрибутов БД"""
        self.clothing_items = {}
        self.recommendations_rules = []
        self.wind_thresholds = {"wind_moderate_min_mps": 5, "wind_strong_min_mps": 10}
        self.humidity_thresholds = {"humidity_high_min_percent": 75}

    def _get_weather_condition_group(self, weather_id: int) -> str:
        """Парсинг: преобразует ID погодного условия openweathermap в группу рекомендаций"""
        if not isinstance(weather_id, int): return "clear"

        # эта пипец господа
        if 200 <= weather_id <= 232: return "thunderstorm"  # Гром
        if 300 <= weather_id <= 321: return "rain"  # Морось
        if 500 <= weather_id <= 504: return "rain"  # Дождь
        if weather_id == 511: return "rain_or_sleet"  # Ледяной дождь
        if 520 <= weather_id <= 531: return "rain"  # Ливневые дожди
        if 600 <= weather_id <= 602: return "snow"  # Cнег
        if 611 <= weather_id <= 616: return "rain_or_sleet"  # Мокрый снег
        if 620 <= weather_id <= 622: return "snow"  # Ливневый снег
        if 701 <= weather_id <= 781: return "clouds"  # Туман, дымка и т.д. - обычно облачно делаем
        if weather_id == 800: return "clear"  # ЯСНО лол
        if 801 <= weather_id <= 802: return "clear"  # Небольшая облачность, рассматриваем как ясно
        if 803 <= weather_id <= 804: return "clouds"  # Значительная облачность, пасмурно
        return "clear"  # По умолчанию

    def get_recommendation(self, temp_feels_like: float, weather_id: int,
                           wind_speed: float, humidity: int) -> str:
        """Генерирует рекомендации на основе погодных условий"""
        weather_condition_group = self._get_weather_condition_group(weather_id)
        recommended_items_id = set()
        additional_notes = []  # Дополнительная информация

        matched_temp_rule = None
        for rule in self.recommendations_rules:
            if rule["temp_min"] <= temp_feels_like < rule["temp_max"]:
                matched_temp_rule = rule
                break

        # Определение группы одежды по погодным условиям
        if matched_temp_rule:
            base_clothes_options = matched_temp_rule.get("base", {})

            current_condition_clothes = []
            if weather_condition_group in base_clothes_options:
                current_condition_clothes = base_clothes_options[weather_condition_group]
            elif "any" in base_clothes_options:  # "Общая" одежда
                current_condition_clothes = base_clothes_options["any"]
            elif weather_condition_group == "thunderstorm" and "rain" in base_clothes_options:  # Грозу делаем как дождь
                current_condition_clothes = base_clothes_options["rain"]
            elif weather_condition_group in ["clear",
                                             "clouds"] and "clear" in base_clothes_options:  # Облака делаем как ясно
                current_condition_clothes = base_clothes_options["clear"]

            # Если есть какие-то "дополнения" - учитываем (см. в БД (или в readme в будущем))
            for item in current_condition_clothes:
                if item.startswith("_NOTE_"):
                    additional_notes.append(item.replace("_NOTE_", ""))
                else:
                    recommended_items_id.add(item)

            # Учитывание "дополнений" по типу сильного ветра, высокой влажности
            addons = matched_temp_rule.get("addons", {})
            if wind_speed >= self.wind_thresholds["wind_strong_min_mps"] and "wind_strong" in addons:
                recommended_items_id.update(item for item in addons["wind_strong"] if not item.startswith("_NOTE_"))
                additional_notes.extend(
                    item.replace("_NOTE_", "") for item in addons["wind_strong"] if item.startswith("_NOTE_"))
            elif wind_speed >= self.wind_thresholds["wind_moderate_min_mps"] and "wind_moderate" in addons:
                recommended_items_id.update(item for item in addons["wind_moderate"] if not item.startswith("_NOTE_"))
                additional_notes.extend(
                    item.replace("_NOTE_", "") for item in addons["wind_moderate"] if item.startswith("_NOTE_"))

            if humidity >= self.humidity_thresholds["humidity_high_min_percent"] and "humidity_high" in addons:
                recommended_items_id.update(item for item in addons["humidity_high"] if not item.startswith("_NOTE_"))
                additional_notes.extend(
                    item.replace("_NOTE_", "") for item in addons["humidity_high"] if item.startswith("_NOTE_"))

            if not recommended_items_id and not additional_notes:
                return "\n🤔 Не удалось подобрать конкретные рекомендации для текущих условий."

            # Подбираем одёжку
            recommendations_list = []
            for item_id in sorted(list(recommended_items_id)):
                item_description = self.clothing_items.get(item_id)
                if item_description:
                    recommendations_list.append(f"🧥 {item_description}")
                else:
                    recommendations_list.append(f"⚠️ Неизвестный предмет: {item_id}")

            output = ""
            if recommendations_list:
                output += "\n✨ **Рекомендуемая одежда:**\n" + "\n".join(recommendations_list)

            if additional_notes:
                output += "\n📌 **Дополнительные советы:**\n" + "\n".join([f"🔸 {note}" for note in additional_notes])

            return output if output else "\n🤔 Рекомендации по одежде для данных условий не найдены."
