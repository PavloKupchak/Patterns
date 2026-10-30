# Міні-СКБД у пам'яті (Python)

Проста реляційна БД у пам'яті з патернами Singleton, Builder та Factory Method.
Потрібен Python 3.10+, зовнішні бібліотеки не потрібні.

## Запуск
```bash
python demo.py                 # приклад використання
python -m unittest -v          # модульні тести
```

## Архітектура
| Клас | Відповідальність |
|---|---|
| `DataType` (+ `IntegerType`, `StringType`, `BooleanType`, `DateType`) | перевірка значень певного типу |
| `Column` | назва, тип, nullable, primary key, foreign key `(table, column)` |
| `Row` | значення одного рядка + унікальний `id` |
| `Table` | CRUD, перевірка типів, унікальності PK і посилань FK |
| `SimpleQuery` | `select` / `where` / `order_by` / `count` / `sum` / `avg` |
| `JoinedTable` | inner join двох таблиць (hash join) |
| `Database` | **Singleton**: єдине сховище таблиць, перевірка FK, транзакції |
| `TableBuilder` | **Builder**: `add_column(...).build()` |
| `TableFactory` | **Factory Method**: таблиця зі словника/JSON-схеми |

## Патерни
- **Singleton**: `Database.__new__` повертає один екземпляр. `Database.reset()` лише для тестів.
- **Builder**: покрокове створення таблиці, потім `db.create_table_with_builder(table)`.
- **Factory Method**: `db.create_table_with_factory(name, schema)`.

## Обмеження
- PK: унікальний і не NULL. FK перевіряється при створенні таблиці (таблиця й колонка мають існувати, інакше `ForeignKeyError`), при `insert`/`update`, а `delete` заборонено для рядка, на який є посилання.
- NULL не бере участі в порівняннях `<`, `>`, `in`; у сортуванні йде в кінець; агрегати його ігнорують.

## Розширення
- **Транзакції**: `with db.transaction(): ...` (rollback при винятку).
- **Агрегати**: `SimpleQuery(table).where(...).count() / .sum(col) / .avg(col)`.

## Як додати новий тип даних
```python
@register_type("positive")
class PositiveType(DataType):
    def validate(self, value):
        return isinstance(value, int) and value > 0
```
Після цього `"type": "positive"` працює в схемі фабрики, інші класи змінювати не треба.