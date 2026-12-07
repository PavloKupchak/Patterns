# errors.py
# Власні винятки. Завдяки їм у main.py можна ловити один WeatherError
# і показувати користувачу зрозуміле повідомлення замість traceback


class WeatherError(Exception):
    """Базовий клас усіх помилок застосунку"""


class CityNotFoundError(WeatherError):
    """Населений пункт не знайдено"""


class ServiceError(WeatherError):
    """Проблема зі зовнішнім сервісом: таймаут, немає мережі, HTTP-помилка"""


class DataFormatError(WeatherError):
    """Сервіс відповів, але дані мають неправильну структуру"""


class HistoryError(WeatherError):
    """Помилка роботи з базою даних SQLite"""
