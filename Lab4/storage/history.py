import sqlite3
from contextlib import closing

from core.config import DB_PATH
from core.errors import HistoryError

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS forecast_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    retrieved_at TEXT NOT NULL,
    forecast_time TEXT NOT NULL,
    temperature_c REAL NOT NULL,
    precipitation_probability INTEGER NOT NULL,
    source TEXT NOT NULL,
    UNIQUE (city, retrieved_at, forecast_time)
)
"""


class WeatherHistory:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        try:
            with closing(self._connect()) as conn, conn:
                conn.execute(CREATE_TABLE_SQL)
        except sqlite3.Error as error:
            raise HistoryError(f"Не вдалося створити базу даних: {error}")

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.create_function("py_lower", 1, lambda s: s.casefold() if s else s)
        return conn

    def save(self, forecast):
        rows = []
        for p in forecast.points:
            rows.append((
                forecast.city.name,
                forecast.city.latitude,
                forecast.city.longitude,
                forecast.retrieved_at.isoformat(timespec="seconds"),
                p.time.isoformat(timespec="minutes"),
                p.temperature_c,
                p.precipitation_probability,
                forecast.source,
            ))

        sql = """INSERT OR IGNORE INTO forecast_history
                 (city, latitude, longitude, retrieved_at, forecast_time,
                  temperature_c, precipitation_probability, source)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)"""
        try:
            with closing(self._connect()) as conn, conn:
                before = conn.total_changes
                conn.executemany(sql, rows)
                return conn.total_changes - before
        except sqlite3.Error as error:
            raise HistoryError(f"Помилка запису в базу даних: {error}")

    def get_recent(self, limit=12):
        sql = """SELECT * FROM forecast_history
                 ORDER BY retrieved_at DESC, forecast_time ASC LIMIT ?"""
        return self._select(sql, (limit,))

    def get_by_city(self, city_name, limit=12):
        sql = """SELECT * FROM forecast_history
                 WHERE py_lower(city) = py_lower(?)
                 ORDER BY retrieved_at DESC, forecast_time ASC LIMIT ?"""
        return self._select(sql, (city_name.strip(), limit))

    def _select(self, sql, params):
        try:
            with closing(self._connect()) as conn:
                return [dict(row) for row in conn.execute(sql, params)]
        except sqlite3.Error as error:
            raise HistoryError(f"Помилка читання з бази даних: {error}")