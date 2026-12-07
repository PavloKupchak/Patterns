# main.py
# Консольний інтерфейс Weather Assistant

import sys

from api.adapter import WeatherAdapter
from api.geocoding import GeocodingClient
from api.provider import OpenMeteoProvider
from core.config import CACHE_TTL_SECONDS, DEFAULT_STRATEGY, INTERVALS_TO_SHOW
from core.errors import WeatherError
from recommendations.strategies import STRATEGIES, create_strategy
from services.cache import ForecastCacheDecorator
from services.facade import WeatherFacade
from storage.history import WeatherHistory

def build_facade():
    """Збираємо всі компоненти докупи в одному місці."""
    provider = OpenMeteoProvider(WeatherAdapter())
    cached_provider = ForecastCacheDecorator(provider, CACHE_TTL_SECONDS)
    return WeatherFacade(GeocodingClient(), cached_provider, WeatherHistory())


class WeatherAssistant:
    def __init__(self, facade, strategy_key=DEFAULT_STRATEGY):
        self.facade = facade
        self.strategy = create_strategy(strategy_key)

    #відображення
    def display_forecast(self, forecast):
        city = forecast.city
        print(f"\nПрогноз для: {city.name}, {city.country} "
              f"({city.latitude:.2f}, {city.longitude:.2f})")
        points = forecast.upcoming(INTERVALS_TO_SHOW)
        if not points:
            print("Немає доступних майбутніх інтервалів")
            return
        for p in points:
            print(f"  {p.time:%d.%m %H:%M}  {p.temperature_c:5.1f}°C  "
                  f"опади: {p.precipitation_probability}%")

    def display_recommendation(self, rec):
        print(f"\n[{rec.strategy_name}]")
        print(f"  Висновок: {rec.verdict}")
        print(f"  Порада:   {rec.advice}")
        print(f"  Чому:     {'; '.join(rec.reasons)}")

    def display_history(self, rows):
        if not rows:
            print("Історія порожня")
            return
        for r in rows:
            print(f"  отримано {r['retrieved_at']} | {r['city']} | "
                  f"на {r['forecast_time']} | {r['temperature_c']}°C | "
                  f"опади {r['precipitation_probability']}%")

    #дії меню
    def show_weather(self, compare_all=False):
        city_name = input("Введіть назву міста: ")
        forecast = self.facade.get_weather(city_name)
        self.display_forecast(forecast)

        if compare_all:
            for strategy_class in STRATEGIES.values():
                self.display_recommendation(strategy_class().recommend(forecast))
        else:
            self.display_recommendation(self.strategy.recommend(forecast))

        if self.facade.last_history_error:
            print("\nУвага: прогноз не збережено в історію -", self.facade.last_history_error)

    def choose_strategy(self):
        keys = list(STRATEGIES.keys())
        for i, key in enumerate(keys, 1):
            print(f"  {i}. {STRATEGIES[key].title}")
        choice = input("Номер стратегії: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(keys):
            self.strategy = create_strategy(keys[int(choice) - 1])
            print("Обрано:", self.strategy.title)
        else:
            print("Невірний вибір")

    def run(self):
        while True:
            print(f"\nWeather Assistant (стратегія: {self.strategy.title})")
            print("1. Отримати прогноз")
            print("2. Обрати стратегію")
            print("3. Порівняти всі стратегії")
            print("4. Остання історія")
            print("5. Історія для міста")
            print("0. Вихід")
            choice = input("> ").strip()

            try:
                if choice == "1":
                    self.show_weather()
                elif choice == "2":
                    self.choose_strategy()
                elif choice == "3":
                    self.show_weather(compare_all=True)
                elif choice == "4":
                    self.display_history(self.facade.history.get_recent())
                elif choice == "5":
                    name = input("Місто (так, як воно в історії): ")
                    self.display_history(self.facade.history.get_by_city(name))
                elif choice == "0":
                    print("До побачення!")
                    break
                else:
                    print("Невірний пункт меню.")
            except WeatherError as error:
                # усі очікувані помилки - просто повідомлення, без аварійного завершення
                print("Помилка:", error)


if __name__ == "__main__":
    try:
        assistant = WeatherAssistant(build_facade())
    except WeatherError as error:
        print("Не вдалося запустити програму:", error)
        sys.exit(1)
    try:
        assistant.run()
    except (KeyboardInterrupt, EOFError):
        print("\nДо побачення!")
