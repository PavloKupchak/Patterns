from core.config import GEOCODING_LANGUAGE
from core.errors import CityNotFoundError, DataFormatError
from core.models import City
from api.http_client import get_json

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


class GeocodingClient:
    def __init__(self, http_get=get_json):
        self.http_get = http_get

    def find_city(self, name):
        name = name.strip()
        if not name:
            raise CityNotFoundError("Назву міста не введено")

        params = {
            "name": name,
            "count": 1,
            "language": GEOCODING_LANGUAGE,
            "format": "json",
        }
        data = self.http_get(GEOCODING_URL, params)

        if not isinstance(data, dict):
            raise DataFormatError("Відповідь геокодера має неправильну структуру")

        results = data.get("results")
        if not results:
            raise CityNotFoundError(f"Населений пункт '{name}' не знайдено")
        if not isinstance(results, list) or not isinstance(results[0], dict):
            raise DataFormatError("Відповідь геокодера має неправильну структуру")

        item = results[0]
        try:
            lat = float(item["latitude"])
            lon = float(item["longitude"])
            return City(
                name=item.get("name", name),
                country=item.get("country", ""),
                latitude=lat,
                longitude=lon,
            )
        except (KeyError, TypeError, ValueError):
            raise DataFormatError("У відповіді геокодера немає коректних координат")