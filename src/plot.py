"""Figures.  Run: python -m src.plot"""
import os, yaml, pandas as pd, matplotlib.pyplot as plt
cfg = yaml.safe_load(open("config.yaml"))
df = pd.read_csv(cfg["output"]["curves_csv"])
fig, ax = plt.subplots(1, 3, figsize=(15, 4))
for m, g in df.groupby("method"):
    s = g.groupby("n_query").best_feasible_fe.agg(["mean", "std"])
    ax[0].plot(s.index, s["mean"], label=m)
    ax[0].fill_between(s.index, s["mean"] - s["std"], s["mean"] + s["std"], alpha=.15)
    ax[1].plot(*zip(*g.groupby("n_query").hit.mean().items()), label=m)
    ax[2].plot(*zip(*g.groupby("n_query").n_infeasible.mean().items()), label=m)
ax[0].set_ylabel("best feasible formation energy (eV/atom)")
ax[1].set_ylabel("fraction of seeds that found a hit")
ax[2].set_ylabel("cumulative infeasible queries")
for a in ax: a.set_xlabel("number of queries"); a.legend()
os.makedirs("figures", exist_ok=True)
plt.tight_layout(); plt.savefig("figures/best_so_far.png", dpi=150)
print("saved figures/best_so_far.png")
