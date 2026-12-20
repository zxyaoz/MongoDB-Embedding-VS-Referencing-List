import time, csv
from pathlib import Path
from pymongo import MongoClient, ASCENDING

client = MongoClient("mongodb://admin:admin123@mongo:27017/?authSource=admin")
db = client["olist_bench"]
OUT = Path("results")
OUT.mkdir(exist_ok=True)

WARMUP = 5
RUNS = 30
SAMPLE_N = 1000  # orders sampled for query timing

def time_query(fn, runs=RUNS, warmup=WARMUP):
    for _ in range(warmup):
        fn()
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn()
        times.append((time.perf_counter() - t0) * 1000)  # ms
    times.sort()
    return sum(times)/len(times), times[len(times)//2]

# Sample order_ids that exist in both schemas
order_ids = [d["order_id"] for d in db["orders_embedded"].find({}, {"order_id":1}).limit(SAMPLE_N)]
print("Sampled orders:", len(order_ids))

# --- Q1: fetch order with items + payments + reviews ---
def q_embedded(oid):
    return db["orders_embedded"].find_one({"order_id": oid})

def q_referenced(oid):
    order = db["orders_ref"].find_one({"order_id": oid})
    if not order: return None
    items = list(db["items_ref"].find({"order_id": oid}))
    pays = list(db["payments_ref"].find({"order_id": oid}))
    revs = list(db["reviews_ref"].find({"order_id": oid}))
    return {"order": order, "items": items, "payments": pays, "reviews": revs}

# Latency: average across sampled orders (single run per order, repeated)
def measure_latency():
    rows = []
    for label, fn in [("embedded", q_embedded), ("referenced", q_referenced)]:
        # warmup
        for oid in order_ids[:5]: fn(oid)
        all_times = []
        for _ in range(RUNS):
            t0 = time.perf_counter()
            for oid in order_ids[:100]:   # 100 orders per timed batch
                fn(oid)
            all_times.append((time.perf_counter() - t0) * 1000)
        all_times.sort()
        mean = sum(all_times)/len(all_times)
        median = all_times[len(all_times)//2]
        rows.append({"schema": label, "query": "order_full_fetch",
                     "mean_ms": round(mean,3), "median_ms": round(median,3)})
        print(label, "mean ms:", round(mean,3), "median:", round(median,3))
    return rows

latency_rows = measure_latency()
with open(OUT/"latency.csv","w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=["schema","query","mean_ms","median_ms"])
    w.writeheader(); w.writerows(latency_rows)

# --- Storage size ---
def coll_size_mb(name):
    st = db.command("collStats", name)
    return st["storageSize"] / (1024*1024)

emb_size = coll_size_mb("orders_embedded")
ref_size = sum(coll_size_mb(c) for c in
               ["orders_ref","items_ref","payments_ref","reviews_ref","customers_ref","products_ref"])
storage_rows = [
    {"schema":"embedded","size_mb":round(emb_size,2)},
    {"schema":"referenced","size_mb":round(ref_size,2)},
]
with open(OUT/"storage.csv","w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=["schema","size_mb"]); w.writeheader(); w.writerows(storage_rows)
print("storage:", storage_rows)

# --- Write throughput: insert N synthetic orders into both schemas ---
N_WRITE = 5000
def write_throughput():
    # embedded: one doc per order with embedded items
    db["write_test_emb"].drop()
    docs = [{"order_id": f"w{i}", "items":[{"product_id":f"p{j}","price":10.0} for j in range(3)],
             "payments":[{"value":30.0}], "reviews":[{"score":5}]} for i in range(N_WRITE)]
    t0 = time.perf_counter()
    db["write_test_emb"].insert_many(docs)
    emb_t = time.perf_counter() - t0
    db["write_test_emb"].drop()

    # referenced: insert into 4 collections
    db["w_orders"].drop(); db["w_items"].drop(); db["w_payments"].drop(); db["w_reviews"].drop()
    t0 = time.perf_counter()
    db["w_orders"].insert_many([{"order_id": f"w{i}"} for i in range(N_WRITE)])
    db["w_items"].insert_many([{"order_id": f"w{i}", "product_id": f"p{j}", "price":10.0}
                               for i in range(N_WRITE) for j in range(3)])
    db["w_payments"].insert_many([{"order_id": f"w{i}", "value":30.0} for i in range(N_WRITE)])
    db["w_reviews"].insert_many([{"order_id": f"w{i}", "score":5} for i in range(N_WRITE)])
    ref_t = time.perf_counter() - t0
    for c in ["w_orders","w_items","w_payments","w_reviews"]: db[c].drop()

    return [
        {"schema":"embedded","orders":N_WRITE,"seconds":round(emb_t,3),
         "docs_per_sec": round(N_WRITE/emb_t,1)},
        {"schema":"referenced","orders":N_WRITE,"seconds":round(ref_t,3),
         "docs_per_sec": round(N_WRITE/ref_t,1)},
    ]

write_rows = write_throughput()
with open(OUT/"throughput.csv","w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=["schema","orders","seconds","docs_per_sec"]); w.writeheader(); w.writerows(write_rows)
print("throughput:", write_rows)

# --- Scalability: latency at increasing N (10k, 50k, full) ---
# We simulate tiers by limiting the number of orders fetched per timed batch
def scalability():
    sizes = [10000, 50000, len(order_ids)]
    rows = []
    for n in sizes:
        sample = order_ids[:min(n, len(order_ids))]
        # embedded
        t0 = time.perf_counter()
        for oid in sample[:200]: q_embedded(oid)
        emb_t = (time.perf_counter()-t0)*1000
        # referenced
        t0 = time.perf_counter()
        for oid in sample[:200]: q_referenced(oid)
        ref_t = (time.perf_counter()-t0)*1000
        rows.append({"tier": n, "embedded_ms": round(emb_t,3), "referenced_ms": round(ref_t,3)})
        print("tier", n, "embedded", round(emb_t,3), "ref", round(ref_t,3))
    return rows

scal_rows = scalability()
with open(OUT/"scalability.csv","w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=["tier","embedded_ms","referenced_ms"]); w.writeheader(); w.writerows(scal_rows)

print("DONE. CSVs in results/")
