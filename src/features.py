"""Step 2: one row per formula + composition features -> pool.csv
Run:  python -m src.features"""
import yaml, numpy as np, pandas as pd
from pymatgen.core import Composition, Element

HALIDES = {"F", "Cl", "Br", "I"}
PROPS = {"X": lambda e: e.X, "radius": lambda e: e.atomic_radius,
         "row": lambda e: e.row, "group": lambda e: e.group,
         "mass": lambda e: e.atomic_mass, "ion_E": lambda e: e.ionization_energy}

def _p(e, f):
    try:
        v = f(e); return float(v) if v is not None else np.nan
    except Exception:
        return np.nan

def site_features(formula):
    comp = Composition(formula)
    els = [e for e in comp.elements]
    X = [e for e in els if e.symbol in HALIDES and comp[e] == 3][0]
    others = [e for e in els if e != X]
    # A = larger atom (lower electronegativity tie-break), B = the other
    others.sort(key=lambda e: (-_p(e, lambda z: z.atomic_radius), _p(e, lambda z: z.X)))
    A, B = others
    f = {"A": A.symbol, "B": B.symbol, "Xs": X.symbol}
    for site, e in (("A", A), ("B", B), ("X", X)):
        for name, fn in PROPS.items():
            f[f"{site}_{name}"] = _p(e, fn)
    # Goldschmidt-like ratio with atomic radii (rough proxy)
    rA, rB, rX = f["A_radius"], f["B_radius"], f["X_radius"]
    f["tolerance"] = (rA + rX) / (np.sqrt(2) * (rB + rX))
    f["dX_BX"] = f["X_X"] - f["B_X"]
    f["dX_AX"] = f["X_X"] - f["A_X"]
    return f

def main():
    cfg = yaml.safe_load(open("config.yaml"))
    raw = pd.read_csv(cfg["data"]["raw_csv"])
    n0 = len(raw)
    # one candidate per composition: keep the lowest-E_hull polymorph
    raw = raw.sort_values("e_above_hull").drop_duplicates("formula").reset_index(drop=True)
    feats = pd.DataFrame([site_features(f) for f in raw["formula"]])
    pool = pd.concat([raw, feats], axis=1)
    num = [c for c in feats.columns if c not in ("A", "B", "Xs")]
    before = len(pool)
    pool = pool.dropna(subset=num + ["e_above_hull", "band_gap"]).reset_index(drop=True)
    pool.to_csv(cfg["data"]["pool_csv"], index=False)
    print(f"raw {n0} -> unique formulas {before} -> pool {len(pool)} (NaN dropped)")
    print("feature columns:", num)

if __name__ == "__main__":
    main()

