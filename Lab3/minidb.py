"""Міні-СКБД у пам'яті.

Патерни: Singleton (Database), Builder (TableBuilder), Factory Method (TableFactory).
Розширення: транзакції (контекстний менеджер) та агрегатні функції (COUNT, SUM, AVG).
"""
from __future__ import annotations

import copy
import datetime
import operator
from abc import ABC, abstractmethod
from contextlib import contextmanager
from typing import Any, Iterable, Iterator

# ======================================================================
# Типи даних (OCP: новий тип = новий клас + @register_type)
# ======================================================================
TYPE_REGISTRY: dict[str, type] = {}


def register_type(name: str):
    """Декоратор: реєструє тип під ім'ям, яким його можна назвати в схемі."""
    def decorator(cls):
        cls.type_name = name
        TYPE_REGISTRY[name] = cls
        return cls
    return decorator


class DataType(ABC):
    """Базовий клас типів даних."""

    type_name = ""
    params: tuple[str, ...] = ()  # які ключі зі схеми передати в конструктор

    @abstractmethod
    def validate(self, value: Any) -> bool:
        """True, якщо значення (не None) допустиме для цього типу."""

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"


@register_type("int")
class IntegerType(DataType):
    def validate(self, value: Any) -> bool:
        return isinstance(value, int) and not isinstance(value, bool)


@register_type("string")
class StringType(DataType):
    params = ("max_length",)

    def __init__(self, max_length: int | None = None) -> None:
        self.max_length = max_length

    def validate(self, value: Any) -> bool:
        return isinstance(value, str) and (self.max_length is None or len(value) <= self.max_length)

    def __repr__(self) -> str:
        return f"StringType({self.max_length})"


@register_type("bool")
class BooleanType(DataType):
    def validate(self, value: Any) -> bool:
        return isinstance(value, bool)


@register_type("date")
class DateType(DataType):
    def validate(self, value: Any) -> bool:
        return isinstance(value, datetime.date)


# ======================================================================
# Column, Row
# ======================================================================
class Column:
    """Опис колонки: назва, тип, nullable, primary key, foreign key (table, column)."""

    def __init__(self, name: str, data_type: DataType, nullable: bool = True,
                 primary_key: bool = False, foreign_key: tuple[str, str] | None = None) -> None:
        if foreign_key is not None:
            foreign_key = tuple(foreign_key)
            if len(foreign_key) != 2:
                raise ValueError("foreign_key має бути кортежем (table, column)")
        self.name = name
        self.data_type = data_type
        self.primary_key = primary_key
        self.nullable = nullable and not primary_key  # PK не може бути NULL
        self.foreign_key = foreign_key

    def validate(self, value: Any) -> bool:
        if value is None:
            return self.nullable
        return self.data_type.validate(value)


class Row:
    """Один рядок: словник {колонка: значення} + унікальний id."""

    def __init__(self, data: dict[str, Any], row_id: int | None = None) -> None:
        self.id = row_id
        self._data = dict(data)

    def __getitem__(self, name: str) -> Any:
        if name not in self._data:
            raise KeyError(f"Unknown column: {name!r}")
        return self._data[name]

    def __contains__(self, name: str) -> bool:
        return name in self._data

    def get(self, name: str, default: Any = None) -> Any:
        return self._data.get(name, default)

    def keys(self):
        return self._data.keys()

    def update(self, changes: dict[str, Any]) -> None:
        self._data.update(changes)

    def to_dict(self) -> dict[str, Any]:
        return dict(self._data)

    def __repr__(self) -> str:
        return f"Row(id={self.id}, {self._data})"


# ======================================================================
# Table (CRUD + обмеження PK/FK)
# ======================================================================
class Table:
    def __init__(self, name: str, columns: Iterable[Column], db: "Database | None" = None) -> None:
        self.name = name
        self.columns = {column.name: column for column in columns}
        self.rows: list[Row] = []
        self.next_id = 1  # лічильник для генерації id
        self._db = db

    # ---- допоміжні ----
    def _validate(self, data: dict[str, Any]) -> None:
        unknown = set(data) - set(self.columns)
        if unknown:
            raise ValueError(f"Unknown columns: {sorted(unknown)}")
        for name, column in self.columns.items():
            value = data.get(name)
            if not column.validate(value):
                raise ValueError(f"Invalid value for column {name}: {value}")

    def _pk(self, data) -> tuple | None:
        pks = [n for n, c in self.columns.items() if c.primary_key]
        return tuple(data[n] for n in pks) if pks else None

    def _check_primary_key(self, data, skip: Row | None = None) -> None:
        pk = self._pk(data)
        if pk is not None and any(r is not skip and self._pk(r) == pk for r in self.rows):
            raise ValueError(f"Duplicate primary key {pk} in table {self.name}")

    def _check_foreign_keys(self, data) -> None:
        if self._db is None:
            return
        for column in self.columns.values():
            value = data.get(column.name)
            if column.foreign_key and value is not None:
                ref_table, ref_column = column.foreign_key
                if not any(r[ref_column] == value for r in self._db.get_table(ref_table).rows):
                    raise ValueError(
                        f"Foreign key violation: {column.name}={value} not found in {ref_table}.{ref_column}")

    def _find(self, row_id: int) -> Row:
        for row in self.rows:
            if row.id == row_id:
                return row
        raise KeyError(f"Row {row_id} not found in table {self.name}")

    # ---- CRUD ----
    def insert(self, row_data: dict[str, Any]) -> Row:
        self._validate(row_data)
        self._check_primary_key(row_data)
        self._check_foreign_keys(row_data)
        row = Row({name: row_data.get(name) for name in self.columns}, self.next_id)  # відсутні колонки = NULL
        self.next_id += 1
        self.rows.append(row)
        return row

    def get(self, row_id: int) -> Row:
        return self._find(row_id)

    def update(self, row_id: int, changes: dict[str, Any]) -> Row:
        row = self._find(row_id)
        merged = {**row.to_dict(), **changes}
        self._validate(merged)
        self._check_primary_key(merged, skip=row)
        self._check_foreign_keys(merged)
        row.update(changes)
        return row

    def delete(self, row_id: int) -> Row:
        row = self._find(row_id)
        if self._db is not None and self._db.is_referenced(self, row):
            raise ValueError(f"Row {row_id} is referenced by a foreign key")
        self.rows.remove(row)
        return row

    def join(self, other: "Table", left_column: str, right_column: str) -> "JoinedTable":
        return JoinedTable(self, other, left_column, right_column)

    def __iter__(self) -> Iterator[Row]:
        return iter(self.rows)

    def __len__(self) -> int:
        return len(self.rows)


# ======================================================================
# JoinedTable (inner join)
# ======================================================================
class JoinedTable:
    """Inner join двох таблиць. Колонки мають імена 'таблиця.колонка'."""

    def __init__(self, left: Table, right: Table, left_column: str, right_column: str) -> None:
        for table, column in ((left, left_column), (right, right_column)):
            if column not in table.columns:
                raise ValueError(f"Unknown column {table.name}.{column}")
        self.columns = [f"{t.name}.{c}" for t in (left, right) for c in t.columns]
        self.rows: list[Row] = []
        index: dict[Any, list[Row]] = {}
        for r in right:
            index.setdefault(r[right_column], []).append(r)
        for l in left:
            for r in index.get(l[left_column], []):
                data = {f"{left.name}.{k}": l[k] for k in left.columns}
                data.update({f"{right.name}.{k}": r[k] for k in right.columns})
                self.rows.append(Row(data, len(self.rows) + 1))

    def __iter__(self) -> Iterator[Row]:
        return iter(self.rows)

    def __len__(self) -> int:
        return len(self.rows)


# ======================================================================
# SimpleQuery (select / where / order_by / агрегати)
# ======================================================================
OPERATORS = {
    "=": operator.eq, "!=": operator.ne, ">": operator.gt, "<": operator.lt,
    ">=": operator.ge, "<=": operator.le, "in": lambda a, b: a in b,
}


class SimpleQuery:
    """Fluent-запит над Table або JoinedTable."""

    def __init__(self, source: Iterable[Row]) -> None:
        self.source = source
        self.selected_columns: list[str] | None = None
        self.filter_conditions: list[tuple[str, str, Any]] = []
        self.sort_column: str | None = None
        self.sort_ascending = True

    def select(self, columns: Iterable[str]) -> "SimpleQuery":
        self.selected_columns = list(columns)
        return self

    def where(self, column: str, op: str, value: Any) -> "SimpleQuery":
        if op not in OPERATORS:
            raise ValueError(f"Unsupported operator: {op}")
        self.filter_conditions.append((column, op, value))
        return self

    def order_by(self, column: str, ascending: bool = True) -> "SimpleQuery":
        self.sort_column, self.sort_ascending = column, ascending
        return self

    def _matches(self, row: Row) -> bool:
        for column, op, value in self.filter_conditions:
            row_value = row[column]
            if row_value is None and op not in ("=", "!="):
                return False  # NULL не порівнюється через <, >, in
            if not OPERATORS[op](row_value, value):
                return False
        return True

    def _filtered(self) -> list[Row]:
        rows = [r for r in self.source if self._matches(r)]
        if self.sort_column:
            col = self.sort_column
            values = sorted((r for r in rows if r[col] is not None),
                            key=lambda r: r[col], reverse=not self.sort_ascending)
            rows = values + [r for r in rows if r[col] is None]  # NULL завжди в кінці
        return rows

    def execute(self) -> list[Row]:
        rows = self._filtered()
        if not self.selected_columns:
            return rows
        return [Row({c: r[c] for c in self.selected_columns}, r.id) for r in rows]

    # ---- агрегати ----
    def count(self) -> int:
        return len(self._filtered())

    def _values(self, column: str) -> list[Any]:
        return [r[column] for r in self._filtered() if r[column] is not None]

    def sum(self, column: str):
        return sum(self._values(column))

    def avg(self, column: str):
        values = self._values(column)
        return sum(values) / len(values) if values else None


# ======================================================================
# Builder
# ======================================================================
class TableBuilder:
    """Builder: покроково описує таблицю, build() створює Table."""

    def __init__(self, name: str) -> None:
        self._name = name
        self._columns: list[Column] = []

    def add_column(self, name: str, data_type: DataType, nullable: bool = True,
                   primary_key: bool = False, foreign_key: tuple[str, str] | None = None) -> "TableBuilder":
        if any(c.name == name for c in self._columns):
            raise ValueError(f"Duplicate column {name}")
        self._columns.append(Column(name, data_type, nullable, primary_key, foreign_key))
        return self

    def build(self, db: "Database | None" = None) -> Table:
        if not self._columns:
            raise ValueError("Table must have at least one column")
        return Table(self._name, self._columns, db)


# ======================================================================
# Factory Method
# ======================================================================
class TableFactory:
    """Factory Method: створює Table з декларативної схеми (dict/JSON)."""

    @staticmethod
    def create_type(spec: dict[str, Any]) -> DataType:
        type_name = spec["type"]
        if type_name not in TYPE_REGISTRY:
            raise ValueError(f"Unknown data type: {type_name}")
        cls = TYPE_REGISTRY[type_name]
        return cls(**{k: spec[k] for k in cls.params if k in spec})

    @classmethod
    def create_table(cls, name: str, schema: dict[str, Any], db: "Database | None" = None) -> Table:
        columns = [
            Column(spec["name"], cls.create_type(spec), spec.get("nullable", True),
                   spec.get("primary_key", False), spec.get("foreign_key"))
            for spec in schema["columns"]
        ]
        if not columns:
            raise ValueError("Schema must contain columns")
        return Table(name, columns, db)


# ======================================================================
# Database (Singleton)
# ======================================================================
class ForeignKeyError(ValueError):
    """Foreign key вказує на неіснуючу таблицю або колонку."""


class Database:
    """Singleton: у застосунку існує лише одна БД."""

    _instance: "Database | None" = None

    def __new__(cls, name: str = "default") -> "Database":
        if cls._instance is None:
            instance = super().__new__(cls)
            instance.name = name
            instance._tables = {}
            cls._instance = instance
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """Знищити єдиний екземпляр (потрібно для тестів)."""
        cls._instance = None

    # ---- керування таблицями ----
    def _register(self, table: Table) -> Table:
        if table.name in self._tables:
            raise ValueError(f"Table {table.name} already exists")
        for column in table.columns.values():
            if column.foreign_key:
                ref_table, ref_column = column.foreign_key
                target = table if ref_table == table.name else self._tables.get(ref_table)
                if target is None:
                    raise ForeignKeyError(f"{table.name}.{column.name}: table {ref_table} does not exist")
                if ref_column not in target.columns:
                    raise ForeignKeyError(f"{table.name}.{column.name}: column {ref_table}.{ref_column} does not exist")
        table._db = self
        self._tables[table.name] = table
        return table

    def create_table(self, name: str, columns: Iterable[Column]) -> Table:
        return self._register(Table(name, columns))

    def create_table_with_builder(self, table: Table) -> Table:
        return self._register(table)

    def create_table_with_factory(self, name: str, schema: dict[str, Any]) -> Table:
        return self._register(TableFactory.create_table(name, schema, self))

    def get_table(self, name: str) -> Table:
        if name not in self._tables:
            raise KeyError(f"Table {name} does not exist")
        return self._tables[name]

    def drop_table(self, name: str) -> None:
        self.get_table(name)
        for t in self._tables.values():
            if any(c.foreign_key and c.foreign_key[0] == name for c in t.columns.values()) and t.name != name:
                raise ValueError(f"Table {name} is referenced by {t.name}")
        del self._tables[name]

    def is_referenced(self, table: Table, row: Row) -> bool:
        for t in self._tables.values():
            for c in t.columns.values():
                if c.foreign_key and c.foreign_key[0] == table.name:
                    value = row[c.foreign_key[1]]
                    if any(r.get(c.name) == value and value is not None for r in t.rows):
                        return True
        return False

    @property
    def tables(self) -> list[str]:
        return list(self._tables)

    # ---- транзакції ----
    @contextmanager
    def transaction(self):
        """commit при нормальному виході, rollback при винятку."""
        tables = dict(self._tables)
        snapshot = {n: (copy.deepcopy(t.rows), t.next_id) for n, t in tables.items()}
        try:
            yield self
        except Exception:
            self._tables = tables
            for name, (rows, next_id) in snapshot.items():
                tables[name].rows, tables[name].next_id = rows, next_id
            raise