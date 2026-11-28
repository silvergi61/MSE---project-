import sys
"""Can the GP learn feasibility at all? Learning curve vs number of training points.
Run: python -m src.diagnose   (diagnostic only: uses all labels, NOT part of the BO loop)"""
import yaml, numpy as np, pandas as pd, matplotlib.pyplot as plt, warnings
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
from scipy.stats import spearmanr
from src.bo import make_gp, prob_in
from src.utils import feature_columns, problem
warnings.filterwarnings("ignore")

cfg = yaml.safe_load(open(sys.argv[sys.argv.index("--config") + 1] if "--config" in sys.argv else "config.yaml"))
pool = pd.read_csv(cfg["data"]["pool_csv"])
y, C, bounds, names, feas, thr = problem(pool, cfg)
sets = {"all features": feature_columns(pool), "6 features": cfg.get("features") or []}
sizes, reps = [5, 10, 20, 40, 80, 120], 20
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for label, cols in sets.items():
    if not cols: continue
    X = pool[cols].to_numpy(float)
    auc_m, auc_s, rho_m = [], [], []
    for n in sizes:
        aucs, rhos = [], []
        for r in range(reps):
            rng = np.random.default_rng(r)
            tr = rng.choice(len(pool), n, replace=False)
            te = np.setdiff1d(np.arange(len(pool)), tr)
            sc = StandardScaler().fit(X[tr]); Xtr, Xte = sc.transform(X[tr]), sc.transform(X[te])
            pf = np.ones(len(te))
            for j, (lo, hi) in enumerate(bounds):
                m, s = make_gp(r).fit(Xtr, C[tr, j]).predict(Xte, return_std=True)
                pf *= prob_in(m, s, lo, hi)
            if feas[te].any() and (~feas[te]).any():
                aucs.append(roc_auc_score(feas[te], pf))
            mu = make_gp(r).fit(Xtr, y[tr]).predict(Xte)
            rhos.append(spearmanr(mu, y[te])[0])
        auc_m.append(np.mean(aucs)); auc_s.append(np.std(aucs)); rho_m.append(np.nanmean(rhos))
        print(f"{label:13s} n={n:3d}  feasibility AUC={np.mean(aucs):.2f}+/-{np.std(aucs):.2f}  "
              f"objective rank-corr={np.nanmean(rhos):.2f}")
    ax[0].errorbar(sizes, auc_m, auc_s, marker="o", capsize=3, label=label)
    ax[1].plot(sizes, rho_m, marker="o", label=label)
B = 20
for a in ax: a.axvline(B, color="gray", ls="--"); a.set_xlabel("training points (random)"); a.legend()
ax[0].axhline(0.5, color="k", lw=.8); ax[0].set_ylabel("feasibility AUC on unseen candidates")
ax[1].axhline(0, color="k", lw=.8); ax[1].set_ylabel("Spearman corr. (formation energy)")
ax[0].set_title("dashed line = our budget (20)")
plt.tight_layout(); plt.savefig("figures/learning_curve.png", dpi=150)
print("saved figures/learning_curve.png")
