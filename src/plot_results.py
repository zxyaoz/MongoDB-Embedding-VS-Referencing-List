import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

OUT = Path("results"); FIG = OUT/"figures"; FIG.mkdir(exist_ok=True)

# 1. Latency bar chart
lat = pd.read_csv(OUT/"latency.csv")
ax = lat.set_index("schema")["mean_ms"].plot(kind="bar", title="Q1 Latency: Embedded vs Referenced")
ax.set_ylabel("Mean latency (ms)")
plt.tight_layout(); plt.savefig(FIG/"latency.png"); plt.close()

# 2. Storage bar chart
st = pd.read_csv(OUT/"storage.csv")
ax = st.set_index("schema")["size_mb"].plot(kind="bar", title="Storage Size (MB)")
ax.set_ylabel("MB")
plt.tight_layout(); plt.savefig(FIG/"storage.png"); plt.close()

# 3. Throughput
th = pd.read_csv(OUT/"throughput.csv")
ax = th.set_index("schema")["docs_per_sec"].plot(kind="bar", title="Write Throughput")
ax.set_ylabel("Orders/sec")
plt.tight_layout(); plt.savefig(FIG/"throughput.png"); plt.close()

# 4. Scalability line chart (sorted by tier)
sc = pd.read_csv(OUT/"scalability.csv")
sc = sc.sort_values("tier")
ax = sc.set_index("tier")[["embedded_ms","referenced_ms"]].plot(kind="line", marker="o", title="Scalability")
ax.set_ylabel("Query batch time (ms)"); ax.set_xlabel("Orders in tier")
plt.tight_layout(); plt.savefig(FIG/"scalability.png"); plt.close()

print("Figures written to", FIG)
