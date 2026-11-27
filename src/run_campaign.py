"""Step 4: run all methods x seeds.  Run: python -m src.run_campaign"""
import os, time, yaml, numpy as np, pandas as pd
from src.bo import run_campaign
from src.utils import feature_columns

def budget_for(n, cfg):
    c = cfg["campaign"]
    return min(c["max_budget"], int(c["pool_fraction_if_small"] * n)) if n < 1500 else c["max_budget"]

def main():
    cfg = yaml.safe_load(open("config.yaml"))
    pool = pd.read_csv(cfg["data"]["pool_csv"])
    X = pool[feature_columns(pool)].to_numpy(float)
    y = -pool["e_above_hull"].to_numpy(float)      # maximize -E_hull
    gap = pool["band_gap"].to_numpy(float)
    lo, hi = cfg["constraint"]["gap_min"], cfg["constraint"]["gap_max"]
    thr = -cfg["objective"]["success_ehull"]
    B = budget_for(len(pool), cfg)
    print(f"pool={len(pool)}  features={X.shape[1]}  budget={B}")
    rows = []
    for m in cfg["campaign"]["methods"]:
        for s in cfg["campaign"]["seeds"]:
            t = time.time()
            hist = run_campaign(X, y, gap, m, B, cfg["campaign"]["n_start"], s, lo, hi,
                                cfg["campaign"]["ucb_beta"])
            best, n_inf = -np.inf, 0
            for k, (i, yi, gi) in enumerate(hist, 1):
                feas = lo <= gi <= hi
                n_inf += (not feas)
                if feas: best = max(best, yi)
                rows.append(dict(method=m, seed=s, n_query=k, idx=i,
                                 formula=pool.formula[i], feasible=feas,
                                 best_feasible_ehull=-best if np.isfinite(best) else np.nan,
                                 hit=bool(np.isfinite(best) and best >= thr),
                                 n_infeasible=n_inf))
            print(f"{m:7s} seed {s:2d}  best E_hull={-best:.4f}  infeasible={n_inf}  ({time.time()-t:.1f}s)")
    df = pd.DataFrame(rows)
    os.makedirs("results", exist_ok=True)
    df.to_csv(cfg["output"]["curves_csv"], index=False)
    # queries to first hit (B+1 if never)
    first = (df[df.hit].groupby(["method", "seed"]).n_query.min()
             .reindex(pd.MultiIndex.from_product([cfg["campaign"]["methods"], cfg["campaign"]["seeds"]],
                                                 names=["method", "seed"])).fillna(B + 1))
    last = df[df.n_query == B].set_index(["method", "seed"])
    summ = pd.DataFrame({"first_hit": first,
                         "final_best_ehull": last.best_feasible_ehull,
                         "n_infeasible": last.n_infeasible}).reset_index()
    agg = summ.groupby("method").agg(["mean", "std"]).drop(columns="seed")
    r = agg.loc["random", ("first_hit", "mean")]
    agg[("AF", "")] = r / agg[("first_hit", "mean")]
    agg.to_csv(cfg["output"]["summary_csv"])
    print(agg.round(3).to_string())

if __name__ == "__main__":
    main()
