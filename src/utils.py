import numpy as np
LABEL_AND_META = {"material_id", "formula", "halide", "e_above_hull", "band_gap",
                  "formation_energy", "is_stable", "crystal_system", "A", "B", "Xs"}

def feature_columns(pool, cfg=None):
    """Numeric input columns only. Labels are never features."""
    if cfg and cfg.get("features"):
        return list(cfg["features"])
    return [c for c in pool.columns if c not in LABEL_AND_META]

def budget_for(n, cfg):
    c = cfg["campaign"]
    return min(c["max_budget"], int(c["pool_fraction_if_small"] * n)) if n < 1500 else c["max_budget"]

def problem(pool, cfg):
    """y (maximize), constraint matrix C, bounds, names, feasible mask, hit threshold."""
    y = -pool[cfg["objective"]["column"]].to_numpy(float)
    names = list(cfg["constraints"])
    C = pool[names].to_numpy(float)
    bounds = [(cfg["constraints"][k]["min"], cfg["constraints"][k]["max"]) for k in names]
    feas = np.all([(C[:, j] >= lo) & (C[:, j] <= hi) for j, (lo, hi) in enumerate(bounds)], axis=0)
    k = min(cfg["objective"]["success_top_k"], int(feas.sum()))
    thr = np.sort(y[feas])[::-1][k - 1]              # k-th best feasible y
    return y, C, bounds, names, feas, thr


def build_features(pool, cfg=None):
    """Build numeric feature matrix X. Optionally append crystal_system one-hot + B valence."""
    X = pool[feature_columns(pool, cfg)].to_numpy(float)
    if cfg and cfg.get("extra_features") == "crys_val":
        import pandas as pd
        crys_cols = sorted(pool["crystal_system"].dropna().unique())
        crys_oh = pd.get_dummies(pool["crystal_system"], dtype=float).reindex(columns=crys_cols, fill_value=0.0).to_numpy(float)
        b_grp = pool["B_group"].to_numpy(float)
        b_val = np.where(b_grp >= 13, b_grp - 10, b_grp).reshape(-1, 1)
        is_p = ((b_grp >= 13) & (b_grp <= 16)).astype(float).reshape(-1, 1)
        X = np.hstack([X, crys_oh, b_val, is_p])
    return X
