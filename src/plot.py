"""Step 5: figures.  Run: python -m src.plot"""
import yaml, pandas as pd, matplotlib.pyplot as plt
cfg = yaml.safe_load(open("config.yaml"))
df = pd.read_csv(cfg["output"]["curves_csv"])
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for m, g in df.groupby("method"):
    s = g.groupby("n_query").best_feasible_ehull.agg(["mean", "std"])
    ax[0].plot(s.index, s["mean"], label=m)
    ax[0].fill_between(s.index, s["mean"] - s["std"], s["mean"] + s["std"], alpha=.2)
    h = g.groupby("n_query").n_infeasible.mean()
    ax[1].plot(h.index, h.values, label=m)
ax[0].set_xlabel("number of queries"); ax[0].set_ylabel("best feasible E above hull (eV/atom)")
ax[0].set_title("mean +/- std over seeds")
ax[1].set_xlabel("number of queries"); ax[1].set_ylabel("cumulative infeasible queries")
for a in ax: a.legend()
plt.tight_layout(); plt.savefig("figures/best_so_far.png", dpi=150)
print("saved figures/best_so_far.png")
