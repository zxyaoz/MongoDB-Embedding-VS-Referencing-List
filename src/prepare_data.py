import pandas as pd
from pathlib import Path

RAW = Path("data/raw")

orders = pd.read_csv(RAW / "olist_orders_dataset.csv")
items = pd.read_csv(RAW / "olist_order_items_dataset.csv")
payments = pd.read_csv(RAW / "olist_order_payments_dataset.csv")
reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")
customers = pd.read_csv(RAW / "olist_customers_dataset.csv")
products = pd.read_csv(RAW / "olist_products_dataset.csv")
sellers = pd.read_csv(RAW / "olist_sellers_dataset.csv")

print("orders:", orders.shape)
print("items:", items.shape)
print("payments:", payments.shape)
print("reviews:", reviews.shape)
print("customers:", customers.shape)
print("products:", products.shape)
print("sellers:", sellers.shape)

# Relationship checks
print("\nOrders with items:", items["order_id"].nunique())
print("Orders with payments:", payments["order_id"].nunique())
print("Orders with reviews:", reviews["order_id"].nunique())

# Sample order
oid = orders["order_id"].iloc[0]
print("\nSample order_id:", oid)
print("items for it:", len(items[items["order_id"] == oid]))
print("payments for it:", len(payments[payments["order_id"] == oid]))
print("reviews for it:", len(reviews[reviews["order_id"] == oid]))
