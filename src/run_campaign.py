import sys
"""Run all methods x seeds.  Run: python -m src.run_campaign"""
import os, time, yaml, numpy as np, pandas as pd
from src.bo import run_campaign, is_feasible
from src.utils import feature_columns, build_features, budget_for, problem

def main():
    cfg = yaml.safe_load(open(sys.argv[sys.argv.index("--config") + 1] if "--config" in sys.argv else "config.yaml"))
    pool = pd.read_csv(cfg["data"]["pool_csv"])
    X = build_features(pool, cfg)
    y, C, bounds, names, feas, thr = problem(pool, cfg)
    B = budget_for(len(pool), cfg)
    meths, seeds = cfg["campaign"]["methods"], cfg["campaign"]["seeds"]
    print(f"pool={len(pool)} features={X.shape[1]} feasible={feas.sum()} budget={B}")
    rows = []
    for m in meths:
        for s in seeds:
            t = time.time()
            hist = run_campaign(X, y, C, bounds, m, B, cfg["campaign"]["n_start"], s,
                                cfg["campaign"]["ucb_beta"])
            best, n_inf = -np.inf, 0
            for k, (i, yi, ci) in enumerate(hist, 1):
                ok = is_feasible(ci, bounds)
                n_inf += (not ok)
                if ok: best = max(best, yi)
                rows.append(dict(method=m, seed=s, n_query=k, idx=i, formula=pool.formula[i],
                                 feasible=ok, best_feasible_fe=-best if np.isfinite(best) else np.nan,
                                 hit=bool(best >= thr), n_infeasible=n_inf))
            print(f"{m:7s} seed {s:2d}  best FE={-best:.3f}  infeasible={n_inf}  ({time.time()-t:.1f}s)")
    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(cfg["output"]["curves_csv"]) or "results", exist_ok=True)
    os.makedirs(os.path.dirname(cfg["output"]["summary_csv"]) or "results", exist_ok=True)
    df.to_csv(cfg["output"]["curves_csv"], index=False)
    first = (df[df.hit].groupby(["method", "seed"]).n_query.min()
             .reindex(pd.MultiIndex.from_product([meths, seeds], names=["method", "seed"]))
             .fillna(B + 1))                          # never found -> B+1 (censored)
    last = df[df.n_query == B].set_index(["method", "seed"])
    summ = pd.DataFrame({"first_hit": first, "found": first <= B,
                         "final_best_fe": last.best_feasible_fe,
                         "n_infeasible": last.n_infeasible}).reset_index()
    agg = summ.drop(columns="seed").groupby("method").agg(["mean", "std"])
    agg[("AF", "")] = agg.loc["random", ("first_hit", "mean")] / agg[("first_hit", "mean")]
    agg.to_csv(cfg["output"]["summary_csv"])
    print(agg.round(3).to_string())
    print("note: first_hit = B+1 when no hit within budget; 'found' = success rate")

if __name__ == "__main__":
    main()
