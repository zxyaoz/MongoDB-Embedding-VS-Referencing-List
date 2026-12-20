import csv
from pathlib import Path
from pymongo import MongoClient

client = MongoClient("mongodb://admin:admin123@mongo:27017/?authSource=admin")
db = client["olist_bench"]
OUT = Path("results"); OUT.mkdir(exist_ok=True)

# Pick a product that appears in many order items
pid = db["items_ref"].aggregate([
    {"$group": {"_id": "$product_id", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}}, {"$limit": 1}
]).next()["_id"]
count_ref = db["items_ref"].count_documents({"product_id": pid})
count_emb = db["orders_embedded"].count_documents({"items.product_id": pid})

# Update product price in referenced (1 doc) vs embedded (many embedded arrays)
old_price = db["products_ref"].find_one({"product_id": pid})["product_id"]  # just to get a key
# Use a synthetic field to avoid destroying data
t0_docs_ref = db["products_ref"].update_one({"product_id": pid}, {"$set": {"bench_flag": True}}).matched_count
t0_docs_emb = db["orders_embedded"].update_many(
    {"items.product_id": pid}, {"$set": {"items.$[el].bench_flag": True}},
    array_filters=[{"el.product_id": pid}]).modified_count

rows = [
    {"schema":"referenced","target":"products_ref","docs_modified": t0_docs_ref,
     "duplication_risk":"low"},
    {"schema":"embedded","target":"orders_embedded","docs_modified": t0_docs_emb,
     "duplication_risk":"high"},
    {"note":"counts", "product_id": pid, "items_ref_occurrences": count_ref,
     "orders_embedded_occurrences": count_emb},
]
with open(OUT/"consistency.csv","w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=["schema","target","docs_modified","duplication_risk","note","product_id","items_ref_occurrences","orders_embedded_occurrences"])
    w.writeheader(); w.writerows(rows)
print(rows)

# Clean up flags
db["products_ref"].update_one({"product_id": pid}, {"$unset": {"bench_flag": ""}})
db["orders_embedded"].update_many({"items.product_id": pid}, {"$unset": {"items.$[el].bench_flag": ""}},
    array_filters=[{"el.product_id": pid}])
