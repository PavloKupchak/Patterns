# Лабораторна робота №2 — Python

Реалізація симуляції управління портом із наслідуванням, абстрактними класами, інтерфейсами, JSON-введенням/виведенням і модульними тестами.

## Файли

- `main.py` — виконання послідовності операцій і створення `output.json`.
- `interfaces.py` — інтерфейси `IPort` та `IShip`.
- `containers.py` — абстрактний `Container` і чотири типи контейнерів.
- `port.py` — клас `Port` і розрахунок відстані.
- `ship.py` — клас `Ship` та обмеження місткості `ShipLimits`.
- `input.json` — приклад сценарію.
- `test_simulation.py` — модульні тести.

## Запуск

Потрібен Python 3.10 або новіший. Зовнішні бібліотеки не потрібні.

```bash
python main.py
```

За замовчуванням програма читає `input.json` і записує результат у `output.json`. Можна вказати власні файли:

```bash
python main.py input.json output.json
```

## Тести

```bash
python -m unittest -v
```

Файл `input.json` використовує формат операцій із прикладу у звіті: `create_port`, `create_container`, `create_ship`, `load`, `unload`, `sail`, `refuel`.
