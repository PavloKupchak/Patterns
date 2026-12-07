# config.py
# Усі налаштування програми в одному місці

DB_PATH = "weather_history.db"   # файл бази даних SQLite
CACHE_TTL_SECONDS = 600          # TTL кешу: 10 хвилин
DEFAULT_STRATEGY = "walk"        # стратегія за замовчуванням: walk / clothes / rain
GEOCODING_LANGUAGE = "uk"        # мова назв міст у відповіді геокодера
FORECAST_DAYS = 2                # 2 дні, щоб завжди були майбутні години (навіть увечері)
INTERVALS_TO_SHOW = 3            # скільки найближчих інтервалів показувати і аналізувати
REQUEST_TIMEOUT = 10             # таймаут HTTP-запиту, секунди
