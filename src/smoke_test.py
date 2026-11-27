"""Step 3: look at the data BEFORE any BO.  Run: python -m src.smoke_test"""
import yaml, os, pandas as pd, matplotlib.pyplot as plt

cfg = yaml.safe_load(open("config.yaml"))
pool = pd.read_csv(cfg["data"]["pool_csv"])
lo, hi = cfg["constraint"]["gap_min"], cfg["constraint"]["gap_max"]
feas = pool.band_gap.between(lo, hi)
hit = feas & (pool.e_above_hull <= cfg["objective"]["success_ehull"])
print(f"pool size            : {len(pool)}")
print(f"by halide            : {pool.halide.value_counts().to_dict()}")
print(f"feasible (gap window): {feas.sum()} ({feas.mean():.1%})")
print(f"hits (feasible & E_hull<=thr): {hit.sum()} ({hit.mean():.2%})")
os.makedirs("figures", exist_ok=True)
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
ax[0].hist(pool.e_above_hull, bins=50); ax[0].set_xlabel("E above hull (eV/atom)"); ax[0].set_ylabel("count")
ax[1].hist(pool.band_gap, bins=50); ax[1].axvspan(lo, hi, alpha=.2, color="g"); ax[1].set_xlabel("PBE band gap (eV)")
for X, g in pool.groupby("halide"):
    ax[2].scatter(g.band_gap, g.e_above_hull, s=8, label=X)
ax[2].axvspan(lo, hi, alpha=.15, color="g"); ax[2].set_xlabel("band gap (eV)"); ax[2].set_ylabel("E above hull"); ax[2].legend()
plt.tight_layout(); plt.savefig("figures/smoke_test.png", dpi=150)
print("saved figures/smoke_test.png")
