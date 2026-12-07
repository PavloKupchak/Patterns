# test_weather.py
# Автоматичні перевірки для експериментів 2-5
# Запуск з кореневої папки (де лежить main.py): python -m unittest discover -s tests -v

import os
import tempfile
import unittest
from datetime import datetime

# Оновлені імпорти з урахуванням структури папок
from api.adapter import WeatherAdapter
from api.geocoding import GeocodingClient
from api.provider import OpenMeteoProvider
from core.errors import (CityNotFoundError, DataFormatError, HistoryError,
                         ServiceError)
from core.models import City
from recommendations.strategies import STRATEGIES, RainStrategy, create_strategy
from services.cache import ForecastCacheDecorator
from services.facade import WeatherFacade
from storage.history import WeatherHistory

LVIV = City("Львів", "Україна", 49.84, 24.03)
KYIV = City("Київ", "Україна", 50.45, 30.52)


def fake_forecast_json(temps=(12.1, 12.8, 13.0, 14.0), probs=(65, 75, 80, 90)):
    times = [f"2026-10-19T{12 + i}:00" for i in range(len(temps))]
    return {
        "utc_offset_seconds": 10800,
        "hourly": {"time": times, "temperature_2m": list(temps),
                   "precipitation_probability": list(probs)},
    }


def make_provider(json_data=None):
    data = json_data or fake_forecast_json()
    return OpenMeteoProvider(WeatherAdapter(), http_get=lambda url, params: data)


class FakeClock:
    def __init__(self):
        self.now = 0

    def __call__(self):
        return self.now


class AdapterTests(unittest.TestCase):
    def test_normal_data(self):
        f = WeatherAdapter().normalize(fake_forecast_json(), LVIV)
        self.assertEqual(len(f.points), 4)
        self.assertEqual(f.points[0].temperature_c, 12.1)

    def test_missing_field(self):
        bad = fake_forecast_json()
        del bad["hourly"]["temperature_2m"]
        with self.assertRaises(DataFormatError):
            WeatherAdapter().normalize(bad, LVIV)

    def test_different_lengths(self):
        bad = fake_forecast_json()
        bad["hourly"]["precipitation_probability"].pop()
        with self.assertRaises(DataFormatError):
            WeatherAdapter().normalize(bad, LVIV)

    def test_wrong_type(self):
        bad = fake_forecast_json()
        bad["hourly"]["temperature_2m"][0] = "тепло"
        with self.assertRaises(DataFormatError):
            WeatherAdapter().normalize(bad, LVIV)


class CacheTests(unittest.TestCase):
    def setUp(self):
        self.provider = make_provider()
        self.clock = FakeClock()
        self.cached = ForecastCacheDecorator(self.provider, 600, clock=self.clock)

    def test_repeat_within_ttl(self):
        self.cached.get_forecast(LVIV)
        self.clock.now = 300
        self.cached.get_forecast(LVIV)
        self.assertEqual(self.provider.requests_count, 1)
        self.assertEqual(self.cached.hits, 1)

    def test_after_ttl(self):
        self.cached.get_forecast(LVIV)
        self.clock.now = 601
        self.cached.get_forecast(LVIV)
        self.assertEqual(self.provider.requests_count, 2)

    def test_different_coordinates(self):
        self.cached.get_forecast(LVIV)
        self.cached.get_forecast(KYIV)
        self.assertEqual(self.provider.requests_count, 2)


class StrategyTests(unittest.TestCase):
    def test_compare_on_same_data(self):
        forecast = WeatherAdapter().normalize(fake_forecast_json(), LVIV)
        # фіксуємо "поточний час", щоб тест не залежав від дати запуску
        forecast.upcoming = lambda count=3, now_local=None: forecast.points[:count]
        for key in STRATEGIES:
            rec = create_strategy(key).recommend(forecast)
            print(f"\n{rec.strategy_name}: {rec.verdict} | {rec.advice}")
            self.assertTrue(rec.verdict)

    def test_strategies_differ(self):
        forecast = WeatherAdapter().normalize(
            fake_forecast_json(temps=(15, 15, 15), probs=(5, 5, 5)), LVIV)
        forecast.upcoming = lambda count=3, now_local=None: forecast.points[:count]
        walk = create_strategy("walk").recommend(forecast)
        rain = create_strategy("rain").recommend(forecast)
        self.assertEqual(walk.verdict, "Чудово для прогулянки")
        self.assertEqual(rain.verdict, "Парасолька не потрібна")

    def test_fewer_than_three_points(self):
        forecast = WeatherAdapter().normalize(fake_forecast_json(temps=(10,), probs=(10,)), LVIV)
        self.assertEqual(len(forecast.upcoming(3, now_local=datetime(2026, 10, 19, 12, 30))), 1)
        rec = RainStrategy().recommend(forecast)
        self.assertTrue(rec.verdict)


class HistoryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.mkdtemp()
        self.path = os.path.join(folder, "test.db")

    def test_persistence_between_runs(self):
        forecast = WeatherAdapter().normalize(fake_forecast_json(), LVIV)
        WeatherHistory(self.path).save(forecast)
        # "перезапуск програми" - новий об'єкт для того ж файлу
        rows = WeatherHistory(self.path).get_recent()
        self.assertEqual(len(rows), 4)

    def test_filter_by_city_and_no_duplicates(self):
        history = WeatherHistory(self.path)
        f1 = WeatherAdapter().normalize(fake_forecast_json(), LVIV)
        f2 = WeatherAdapter().normalize(fake_forecast_json(), KYIV)
        history.save(f1)
        history.save(f1)   # повторне збереження того ж прогнозу не дублюється
        history.save(f2)
        self.assertEqual(len(history.get_by_city("львів")), 4)
        self.assertEqual(len(history.get_by_city("київ")), 4)

    def test_sql_injection_is_harmless(self):
        history = WeatherHistory(self.path)
        self.assertEqual(history.get_by_city("x'; DROP TABLE forecast_history;--"), [])
        self.assertEqual(history.get_recent(), [])


class ErrorTests(unittest.TestCase):
    def test_city_not_found(self):
        geo = GeocodingClient(http_get=lambda url, params: {"generationtime_ms": 0.3})
        with self.assertRaises(CityNotFoundError):
            geo.find_city("Абракадабра")

    def test_geocoder_bad_structure(self):
        geo = GeocodingClient(http_get=lambda url, params: {"results": ["Львів"]})
        with self.assertRaises(DataFormatError):
            geo.find_city("Львів")

    def test_http_error_is_service_error(self):
        def http_500(url, params):
            raise ServiceError("Сервіс повернув HTTP-помилку 500")
        with self.assertRaises(ServiceError):
            GeocodingClient(http_get=http_500).find_city("Львів")

    def test_service_down(self):
        def broken(url, params):
            raise ServiceError("Сервіс недоступний")
        with self.assertRaises(ServiceError):
            OpenMeteoProvider(WeatherAdapter(), http_get=broken).get_forecast(LVIV)

    def test_database_error_does_not_lose_forecast(self):
        class BrokenHistory:
            def save(self, forecast):
                raise HistoryError("диск заповнений")

        class FakeGeo:
            def find_city(self, name):
                return LVIV

        facade = WeatherFacade(FakeGeo(), make_provider(), BrokenHistory())
        forecast = facade.get_weather("Львів")
        self.assertEqual(len(forecast.points), 4)        # прогноз все одно отримали
        self.assertEqual(facade.last_history_error, "диск заповнений")


if __name__ == "__main__":
    unittest.main()