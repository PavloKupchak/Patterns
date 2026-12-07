from core.config import FORECAST_DAYS
from api.http_client import get_json

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


class ForecastProvider:
    def get_forecast(self, city):
        raise NotImplementedError


class OpenMeteoProvider(ForecastProvider):
    def __init__(self, adapter, http_get=get_json):
        self.adapter = adapter
        self.http_get = http_get
        self.requests_count = 0

    def get_forecast(self, city):
        params = {
            "latitude": city.latitude,
            "longitude": city.longitude,
            "hourly": "temperature_2m,precipitation_probability",
            "forecast_days": FORECAST_DAYS,
            "timezone": "auto",
        }
        self.requests_count += 1
        data = self.http_get(FORECAST_URL, params)
        return self.adapter.normalize(data, city)