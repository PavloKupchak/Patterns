from datetime import datetime, timezone

from core.errors import DataFormatError
from core.models import ForecastPoint, WeatherForecast


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class WeatherAdapter:
    def normalize(self, data, city):
        if not isinstance(data, dict):
            raise DataFormatError("Відповідь прогнозу має неправильну структуру")

        hourly = data.get("hourly")
        if not isinstance(hourly, dict):
            raise DataFormatError("У відповіді немає блоку 'hourly'")

        times = hourly.get("time")
        temps = hourly.get("temperature_2m")
        probs = hourly.get("precipitation_probability")

        for field_name, value in (("time", times),
                                  ("temperature_2m", temps),
                                  ("precipitation_probability", probs)):
            if not isinstance(value, list):
                raise DataFormatError(f"Поле '{field_name}' відсутнє або не є списком")

        if not (len(times) == len(temps) == len(probs)):
            raise DataFormatError("Масиви time, temperature_2m та precipitation_probability різної довжини")
        if len(times) == 0:
            raise DataFormatError("Сервіс повернув порожній прогноз")

        points = []
        for raw_time, temp, prob in zip(times, temps, probs):
            try:
                moment = datetime.fromisoformat(raw_time)
            except (TypeError, ValueError):
                raise DataFormatError(f"Неправильний формат часу: {raw_time!r}")
            if not _is_number(temp) or not _is_number(prob):
                raise DataFormatError("Температура або ймовірність опадів не є числом")
            points.append(ForecastPoint(moment, float(temp), int(prob)))

        offset = data.get("utc_offset_seconds", 0)
        if not isinstance(offset, int):
            raise DataFormatError("Неправильний формат поля 'utc_offset_seconds'")

        return WeatherForecast(
            city=city,
            points=points,
            utc_offset_seconds=offset,
            retrieved_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )