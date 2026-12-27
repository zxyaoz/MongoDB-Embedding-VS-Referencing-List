# Embedding vs Referencing in MongoDB — Olist Benchmark

**Course:** SEG2102 Database Management Systems  
**Assessment:** Final Assessment (30%)  
**Name:** Choong Xin Yao (23101710)

---

## Problem Statement

MongoDB's flexible schema allows the same relational data to be modelled either by embedding related documents or by referencing them across collections. This project empirically evaluates how this schema design choice affects query latency, storage size, write throughput, scalability, data consistency, and access control using the Olist multi-table e-commerce dataset.

---

## Dataset

**Olist Brazilian E-Commerce Public Dataset** (Kaggle)  
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

**Licence:** CC BY-NC-SA 4.0

Download the CSV files and place them in `data/raw/`. This folder is gitignored due to file size (~120 MB).

Tables used: `orders`, `order_items`, `order_payments`, `order_reviews`, `customers`, `products`, `sellers`, `product_category_name_translation`.  
`geolocation` is excluded (not central to the schema comparison).

---

## Environment

- **MongoDB 7.0** — Docker container `mongo-bench`
- **Python 3.11** — Docker container `python-bench` (pymongo, pandas, matplotlib, numpy)
- Both containers share Docker bridge network `bench-net`
- Connection string: `mongodb://admin:admin123@mongo:27017/?authSource=admin`

See `docs/environment.txt` for full hardware/software details.

---

## Setup
```bash
docker compose up -d --build
```

## Reproduce the Results
```bash
# 1. Inspect and prepare data
docker exec -it python-bench python src/prepare_data.py

# 2. Load embedded schema (orders with embedded items/payments/reviews)
docker exec -it python-bench python src/load_embedded.py

# 3. Load referenced schema (six normalized collections)
docker exec -it python-bench python src/load_referenced.py

# 4. Run benchmarks (latency, storage, throughput, scalability)
docker exec -it python-bench python src/benchmark.py

# 5. Run consistency test
docker exec -it python-bench python src/consistency_test.py

# 6. Access control demo (RBAC + field-level views)
docker exec -i mongo-bench mongosh -u admin -p admin123 --authenticationDatabase admin < src/access_control_demo.js

# 7. Generate figures
docker exec -it python-bench python src/plot_results.py
```
## Verification

After running the pipeline, you should see these key outputs:

| Check | Expected result |
|---|---|
| Embedded documents loaded | about 99,441 |
| Referenced collections | 6 collections with about 99k–112k documents each |
| Q1 mean latency | embedded about 19.9 ms, referenced about 80.5 ms |
| Storage size | embedded about 47 MB, referenced about 66 MB |
| Write throughput | embedded about 167k/sec, referenced about 35k/sec |
| Product update propagation | 431 documents (embedded), 1 document (referenced) |
| Access control demo | readonly_user created, two views created, no errors |

If your numbers fall within about 5% of these values, the setup is working.

