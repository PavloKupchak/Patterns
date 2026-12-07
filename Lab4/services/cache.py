import time
from api.provider import ForecastProvider

class ForecastCacheDecorator(ForecastProvider):
    def __init__(self, provider, ttl_seconds, clock=time.monotonic):
        self.provider = provider
        self.ttl = ttl_seconds
        self.clock = clock
        self.cache = {}
        self.hits = 0
        self.misses = 0

    def _make_key(self, city):
        return (round(city.latitude, 4), round(city.longitude, 4))

    def get_forecast(self, city):
        key = self._make_key(city)
        now = self.clock()

        if key in self.cache:
            saved_at, forecast = self.cache[key]
            if now - saved_at < self.ttl:
                self.hits += 1
                return forecast

        self.misses += 1
        forecast = self.provider.get_forecast(city)
        self.cache[key] = (now, forecast)
        return forecast