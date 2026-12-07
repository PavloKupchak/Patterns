from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

@dataclass
class City:
    name: str
    country: str
    latitude: float
    longitude: float


@dataclass
class ForecastPoint:
    """Один часовий інтервал прогнозу (одна година)."""
    time: datetime                    # час, для якого дійсний прогноз (місцевий час міста)
    temperature_c: float              # температура, °C
    precipitation_probability: int    # ймовірність опадів, %


@dataclass
class WeatherForecast:
    city: City
    points: list                      # список ForecastPoint
    utc_offset_seconds: int           # зсув часового поясу міста відносно UTC
    retrieved_at: datetime            # КОЛИ прогноз отримано (UTC)
    source: str = "Open-Meteo"

    def upcoming(self, count=3, now_local=None):
        """Повертає count найближчих інтервалів, починаючи з поточної години.

        now_local можна передати вручну це потрібно для тестів
        """
        if now_local is None:
            utc_now = datetime.now(timezone.utc).replace(tzinfo=None)
            now_local = utc_now + timedelta(seconds=self.utc_offset_seconds)
        current_hour = now_local.replace(minute=0, second=0, microsecond=0)

        future = [p for p in self.points if p.time >= current_hour]
        return future[:count]   # якщо їх менше трьох - просто поверне скільки є
