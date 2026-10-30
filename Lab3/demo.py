from minidb import *

db = Database("mydb")

users = (TableBuilder("users")
         .add_column("id", IntegerType(), primary_key=True, nullable=False)
         .add_column("name", StringType(50), nullable=False)
         .add_column("age", IntegerType())
         .build(db=db))
db.create_table_with_builder(users)

orders = db.create_table_with_factory("orders", {
    "columns": [
        {"name": "id", "type": "int", "nullable": False, "primary_key": True},
        {"name": "user_id", "type": "int", "nullable": False, "foreign_key": ("users", "id")},
        {"name": "product", "type": "string", "nullable": False, "max_length": 100},
    ]})

users.insert({"id": 1, "name": "Anna", "age": 30})
users.insert({"id": 2, "name": "Bohdan", "age": 25})
orders.insert({"id": 1, "user_id": 1, "product": "Laptop"})
orders.insert({"id": 2, "user_id": 1, "product": "Mouse"})
orders.insert({"id": 3, "user_id": 2, "product": "Phone"})

print(SimpleQuery(users).where("age", ">", 26).select(["name"]).execute())
print(SimpleQuery(users).order_by("age", ascending=False).execute())
print("avg age:", SimpleQuery(users).avg("age"))

joined = users.join(orders, "id", "user_id")
print(SimpleQuery(joined).select(["users.name", "orders.product"]).order_by("orders.product").execute())

try:
    with db.transaction():
        users.insert({"id": 3, "name": "Clara", "age": 40})
        orders.insert({"id": 4, "user_id": 99, "product": "Ghost"})  # FK помилка
except ValueError as e:
    print("rollback:", e, "| users:", len(users))