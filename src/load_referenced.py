import pandas as pd
from pathlib import Path
from pymongo import MongoClient, ASCENDING

RAW = Path("data/raw")
client = MongoClient("mongodb://admin:admin123@mongo:27017/?authSource=admin")
db = client["olist_bench"]

for c in ["orders_ref", "items_ref", "payments_ref", "reviews_ref", "customers_ref", "products_ref"]:
    db[c].drop()

orders = pd.read_csv(RAW / "olist_orders_dataset.csv")
items = pd.read_csv(RAW / "olist_order_items_dataset.csv")
payments = pd.read_csv(RAW / "olist_order_payments_dataset.csv")
reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")
customers = pd.read_csv(RAW / "olist_customers_dataset.csv")
products = pd.read_csv(RAW / "olist_products_dataset.csv")

db["orders_ref"].insert_many(orders.to_dict("records"))
db["items_ref"].insert_many(items.to_dict("records"))
db["payments_ref"].insert_many(payments.to_dict("records"))
db["reviews_ref"].insert_many(reviews.to_dict("records"))
db["customers_ref"].insert_many(customers.to_dict("records"))
db["products_ref"].insert_many(products.to_dict("records"))

db["orders_ref"].create_index([("order_id", ASCENDING)])
db["orders_ref"].create_index([("customer_id", ASCENDING)])
db["items_ref"].create_index([("order_id", ASCENDING)])
db["items_ref"].create_index([("product_id", ASCENDING)])
db["payments_ref"].create_index([("order_id", ASCENDING)])
db["reviews_ref"].create_index([("order_id", ASCENDING)])
db["customers_ref"].create_index([("customer_id", ASCENDING)])
db["products_ref"].create_index([("product_id", ASCENDING)])

for c in ["orders_ref", "items_ref", "payments_ref", "reviews_ref", "customers_ref", "products_ref"]:
    print(c, db[c].count_documents({}))
