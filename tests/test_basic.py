import os, numpy as np, pandas as pd, pytest
from src.bo import Oracle, run_campaign

B2 = [(1.8, 3.1), (-1.0, 0.05)]
def toy(n=200, seed=0):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, 4))
    C = np.c_[2.5 + X[:, 1], np.abs(0.05 * X[:, 2])]
    return X, -np.abs(X[:, 0]), C

def test_oracle_hides_labels():
    o = Oracle([1, 2, 3], [[0, 0], [0, 0], [0, 0]])
    assert not hasattr(o, "y") and not hasattr(o, "C")
    o.query(1)
    with pytest.raises(ValueError):
        o.query(1)

def test_budget_and_no_repeats():
    X, y, C = toy()
    for m in ["random", "greedy", "ei", "ucb", "ei_rf"]:
        idx = [h[0] for h in run_campaign(X, y, C, B2, m, 25, 5, 0)]
        assert len(idx) == 25 and len(set(idx)) == 25

def test_labels_match_table():
    X, y, C = toy()
    for i, yi, ci in run_campaign(X, y, C, B2, "ei", 15, 5, 1):
        assert yi == y[i] and np.allclose(ci, C[i])

@pytest.mark.skipif(not os.path.exists("data/processed/pool.csv"), reason="run features first")
def test_pool():
    p = pd.read_csv("data/processed/pool.csv")
    assert len(p) >= 200 and p.formula.is_unique
    assert p.formation_energy.notna().all()
