import logging
from core.errors import HistoryError

class WeatherFacade:
    def __init__(self, geocoder, forecast_provider, history):
        self.geocoder = geocoder
        self.forecast_provider = forecast_provider
        self.history = history
        self.last_history_error = None

    def get_weather(self, city_name):
        city = self.geocoder.find_city(city_name)
        forecast = self.forecast_provider.get_forecast(city)

        self.last_history_error = None
        try:
            self.history.save(forecast)
        except HistoryError as error:
            logging.warning("History error: %s", error)
            self.last_history_error = str(error)

        return forecast