"""Look at the data BEFORE any BO.  Run: python -m src.smoke_test"""
import os, yaml, numpy as np, pandas as pd, matplotlib.pyplot as plt
from src.utils import problem, budget_for

cfg = yaml.safe_load(open("config.yaml"))
pool = pd.read_csv(cfg["data"]["pool_csv"])
y, C, bounds, names, feas, thr = problem(pool, cfg)
hit = feas & (y >= thr)
B = budget_for(len(pool), cfg)
print(f"pool size  : {len(pool)}   by halide: {pool.halide.value_counts().to_dict()}")
for j, nm in enumerate(names):
    ok = (C[:, j] >= bounds[j][0]) & (C[:, j] <= bounds[j][1])
    print(f"  {nm:13s} in {bounds[j]}: {ok.sum()}")
print(f"feasible (all constraints): {feas.sum()} ({feas.mean():.1%})")
print(f"hits (top-{cfg['objective']['success_top_k']} feasible): {hit.sum()}  "
      f"-> formation energy <= {-thr:.3f} eV/atom")
print("hit formulas:", pool.formula[hit].tolist())
print(f"budget: {B} queries ({cfg['campaign']['n_start']} starts)  "
      f"random P(at least one hit) ~ {1 - np.prod([(len(pool)-hit.sum()-i)/(len(pool)-i) for i in range(B)]):.2f}")
os.makedirs("figures", exist_ok=True)
fe = pool[cfg["objective"]["column"]]
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].scatter(pool.band_gap[~feas], fe[~feas], s=8, c="lightgray", label="infeasible")
ax[0].scatter(pool.band_gap[feas], fe[feas], s=12, c="tab:blue", label="feasible")
ax[0].scatter(pool.band_gap[hit], fe[hit], s=60, marker="*", c="tab:red", label="hit")
ax[0].axvspan(*bounds[names.index("band_gap")], alpha=.12, color="g")
ax[0].set_xlabel("PBE band gap (eV)"); ax[0].set_ylabel("formation energy (eV/atom)"); ax[0].legend()
ax[1].hist(fe[feas], bins=25); ax[1].axvline(-thr, color="r", ls="--", label="hit threshold")
ax[1].set_xlabel("formation energy of feasible candidates (eV/atom)"); ax[1].set_ylabel("count"); ax[1].legend()
plt.tight_layout(); plt.savefig("figures/smoke_test2.png", dpi=150)
print("saved figures/smoke_test2.png")
