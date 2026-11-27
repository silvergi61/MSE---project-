import numpy as np, pandas as pd, os, pytest
from src.bo import Oracle, run_campaign

def toy(n=200, seed=0):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, 4))
    return X, -np.abs(X[:, 0]), 2.5 + X[:, 1]

def test_oracle_hides_labels():
    o = Oracle([1, 2, 3], [0, 0, 0])
    assert not hasattr(o, "y") and not hasattr(o, "gap")
    o.query(1)
    with pytest.raises(ValueError):
        o.query(1)

def test_budget_and_no_repeats():
    X, y, g = toy()
    for m in ["random", "greedy", "ei", "ucb"]:
        h = run_campaign(X, y, g, m, 30, 5, 0, 1.8, 3.1)
        idx = [i for i, *_ in h]
        assert len(idx) == 30 and len(set(idx)) == 30

def test_labels_match_table():
    X, y, g = toy()
    for i, yi, gi in run_campaign(X, y, g, "ei", 20, 5, 1, 1.8, 3.1):
        assert yi == y[i] and gi == g[i]

@pytest.mark.skipif(not os.path.exists("data/processed/pool.csv"), reason="run features first")
def test_pool():
    p = pd.read_csv("data/processed/pool.csv")
    assert len(p) >= 200, "pool too small for BO"
    assert p.formula.is_unique
