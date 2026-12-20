import pandas as pd
from pathlib import Path
from pymongo import MongoClient, ASCENDING

RAW = Path("data/raw")
client = MongoClient("mongodb://admin:admin123@mongo:27017/?authSource=admin")
db = client["olist_bench"]
coll = db["orders_embedded"]
coll.drop()

orders = pd.read_csv(RAW / "olist_orders_dataset.csv")
items = pd.read_csv(RAW / "olist_order_items_dataset.csv")
payments = pd.read_csv(RAW / "olist_order_payments_dataset.csv")
reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")
customers = pd.read_csv(RAW / "olist_customers_dataset.csv")

# group children by order_id
items_g = items.groupby("order_id").apply(lambda d: d.to_dict("records")).to_dict()
pay_g = payments.groupby("order_id").apply(lambda d: d.to_dict("records")).to_dict()
rev_g = reviews.groupby("order_id").apply(lambda d: d.to_dict("records")).to_dict()
cust_map = customers.set_index("customer_id").to_dict("index")

docs = []
for _, o in orders.iterrows():
    oid = o["order_id"]
    cust = cust_map.get(o["customer_id"], {})
    docs.append({
        "order_id": oid,
        "order_status": o["order_status"],
        "order_purchase_timestamp": str(o["order_purchase_timestamp"]),
        "customer": cust,
        "items": items_g.get(oid, []),
        "payments": pay_g.get(oid, []),
        "reviews": rev_g.get(oid, []),
    })

coll.insert_many(docs)
coll.create_index([("order_id", ASCENDING)])
coll.create_index([("customer.customer_id", ASCENDING)])
coll.create_index([("order_purchase_timestamp", ASCENDING)])

print("Embedded docs inserted:", coll.count_documents({}))
