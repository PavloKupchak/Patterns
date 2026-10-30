import datetime
import unittest

from minidb import *


class Base(unittest.TestCase):
    def setUp(self):
        Database.reset()
        self.db = Database("test")
        self.users = self.db.create_table("users", [
            Column("id", IntegerType(), nullable=False, primary_key=True),
            Column("name", StringType(5), nullable=False),
            Column("age", IntegerType()),
        ])
        self.orders = self.db.create_table("orders", [
            Column("id", IntegerType(), primary_key=True),
            Column("user_id", IntegerType(), nullable=False, foreign_key=("users", "id")),
            Column("product", StringType(), nullable=False),
        ])


class CrudTests(Base):
    def test_insert_assigns_unique_ids(self):
        a = self.users.insert({"id": 1, "name": "Ann", "age": 20})
        b = self.users.insert({"id": 2, "name": "Bob"})
        self.assertEqual((a.id, b.id), (1, 2))
        self.assertIsNone(b["age"])

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.users.insert({"id": "x", "name": "Ann"})          # тип
        with self.assertRaises(ValueError):
            self.users.insert({"id": 1, "name": None})              # not null
        with self.assertRaises(ValueError):
            self.users.insert({"id": 1, "name": "TooLongName"})     # max_length
        with self.assertRaises(ValueError):
            self.users.insert({"id": 1, "name": "A", "zzz": 1})     # невідома колонка
        with self.assertRaises(ValueError):
            self.users.insert({"id": True, "name": "A"})            # bool не int

    def test_update_and_delete(self):
        row = self.users.insert({"id": 1, "name": "Ann"})
        self.users.update(row.id, {"age": 31})
        self.assertEqual(self.users.get(row.id)["age"], 31)
        with self.assertRaises(ValueError):
            self.users.update(row.id, {"name": None})
        self.users.delete(row.id)
        self.assertEqual(len(self.users), 0)
        with self.assertRaises(KeyError):
            self.users.get(row.id)

    def test_date_and_bool_types(self):
        self.assertTrue(DateType().validate(datetime.date(2026, 1, 1)))
        self.assertFalse(DateType().validate("2026-01-01"))
        self.assertTrue(BooleanType().validate(False))
        self.assertFalse(BooleanType().validate(0))


class KeyTests(Base):
    def test_primary_key_unique(self):
        self.users.insert({"id": 1, "name": "Ann"})
        with self.assertRaises(ValueError):
            self.users.insert({"id": 1, "name": "Bob"})
        r = self.users.insert({"id": 2, "name": "Bob"})
        with self.assertRaises(ValueError):
            self.users.update(r.id, {"id": 1})

    def test_foreign_key_checked_on_insert(self):
        self.users.insert({"id": 1, "name": "Ann"})
        self.orders.insert({"id": 1, "user_id": 1, "product": "x"})
        with self.assertRaises(ValueError):
            self.orders.insert({"id": 2, "user_id": 99, "product": "y"})

    def test_invalid_fk_at_table_creation(self):
        with self.assertRaises(ForeignKeyError):
            self.db.create_table("a", [Column("x", IntegerType(), foreign_key=("nope", "id"))])
        with self.assertRaises(ForeignKeyError):
            self.db.create_table("b", [Column("x", IntegerType(), foreign_key=("users", "nope"))])

    def test_cannot_delete_referenced_row(self):
        u = self.users.insert({"id": 1, "name": "Ann"})
        self.orders.insert({"id": 1, "user_id": 1, "product": "x"})
        with self.assertRaises(ValueError):
            self.users.delete(u.id)


class PatternTests(Base):
    def test_singleton(self):
        self.assertIs(Database("other"), self.db)
        Database.reset()
        self.assertIsNot(Database("new"), self.db)

    def test_builder(self):
        t = (TableBuilder("t").add_column("id", IntegerType(), primary_key=True)
             .add_column("n", StringType(3)).build(db=self.db))
        self.db.create_table_with_builder(t)
        self.assertIs(self.db.get_table("t"), t)
        self.assertFalse(t.columns["id"].nullable)
        with self.assertRaises(ValueError):
            TableBuilder("e").build()

    def test_factory_and_new_type(self):
        @register_type("positive")
        class PositiveType(DataType):
            def validate(self, value):
                return isinstance(value, int) and value > 0
        t = self.db.create_table_with_factory("p", {"columns": [
            {"name": "id", "type": "int", "primary_key": True},
            {"name": "qty", "type": "positive"},
            {"name": "ref", "type": "int", "foreign_key": ["users", "id"]},
        ]})
        t.insert({"id": 1, "qty": 5})
        with self.assertRaises(ValueError):
            t.insert({"id": 2, "qty": -1})
        with self.assertRaises(ValueError):
            TableFactory.create_type({"type": "unknown"})


class QueryTests(Base):
    def setUp(self):
        super().setUp()
        for i, (n, a) in enumerate([("Ann", 30), ("Bob", 25), ("Cid", None), ("Dan", 40)], 1):
            self.users.insert({"id": i, "name": n, "age": a})

    def test_where_select_order(self):
        res = SimpleQuery(self.users).where("age", ">", 26).select(["name"]).order_by("age", False).execute()
        self.assertEqual([r["name"] for r in res], ["Dan", "Ann"])
        self.assertEqual(list(res[0].keys()), ["name"])

    def test_null_sorted_last_and_not_compared(self):
        names = [r["name"] for r in SimpleQuery(self.users).order_by("age").execute()]
        self.assertEqual(names, ["Bob", "Ann", "Dan", "Cid"])
        self.assertEqual(SimpleQuery(self.users).where("age", "<", 100).count(), 3)

    def test_aggregates(self):
        q = SimpleQuery(self.users)
        self.assertEqual((q.count(), q.sum("age"), q.avg("age")), (4, 95, 95 / 3))

    def test_join(self):
        self.orders.insert({"id": 1, "user_id": 1, "product": "a"})
        self.orders.insert({"id": 2, "user_id": 1, "product": "b"})
        self.orders.insert({"id": 3, "user_id": 2, "product": "c"})
        joined = self.users.join(self.orders, "id", "user_id")
        self.assertEqual(len(joined), 3)  # inner: без Cid та Dan
        res = SimpleQuery(joined).where("users.name", "=", "Ann").select(["orders.product"]).execute()
        self.assertEqual([r["orders.product"] for r in res], ["a", "b"])


class TransactionTests(Base):
    def test_commit_and_rollback(self):
        with self.db.transaction():
            self.users.insert({"id": 1, "name": "Ann"})
        self.assertEqual(len(self.users), 1)
        with self.assertRaises(ValueError):
            with self.db.transaction():
                self.users.insert({"id": 2, "name": "Bob"})
                self.users.insert({"id": 1, "name": "Dup"})
        self.assertEqual([r["id"] for r in self.users], [1])
        self.assertEqual(self.users.insert({"id": 2, "name": "Bob"}).id, 2)  # next_id відкотився


if __name__ == "__main__":
    unittest.main()