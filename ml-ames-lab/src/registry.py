"""Універсальний реєстр для фабрик.

Pattern: Factory — об'єкт створюється за іменем (рядком із конфігурації).
Реєстр сам знаходить усі модулі пакета, тому щоб додати нову реалізацію,
достатньо створити новий файл із класом, позначеним @register("ім'я"),
і додати запис у configs/config.yaml. Наявні модулі не змінюються.
"""
import importlib
import pkgutil


class Registry:
    def __init__(self, kind: str, package: str):
        self.kind = kind
        self.package = package
        self._items: dict = {}
        self._discovered = False

    def register(self, name: str):
        def decorator(cls):
            self._items[name] = cls
            cls.name = name
            return cls
        return decorator

    def _discover(self) -> None:
        if self._discovered:
            return
        self._discovered = True
        pkg = importlib.import_module(self.package)
        for info in pkgutil.iter_modules(pkg.__path__):
            importlib.import_module(f"{self.package}.{info.name}")

    def names(self) -> list:
        self._discover()
        return sorted(self._items)

    def create(self, name: str, **params):
        self._discover()
        if name not in self._items:
            raise KeyError(f"Невідомий {self.kind} '{name}'. Доступні: {sorted(self._items)}")
        return self._items[name](**params)
