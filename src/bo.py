"""GP surrogates, constrained acquisition, and a label-hiding Oracle.
Convention: objective y is MAXIMIZED (we pass y = -formation_energy)."""
import numpy as np
from scipy.stats import norm, qmc
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

class Oracle:
    """Holds hidden labels. The ONLY way to see them is query(i).
    y: (n,) objective;  C: (n, m) constraint columns."""
    def __init__(self, y, C):
        self._y = np.asarray(y, float)
        self._C = np.asarray(C, float).reshape(len(self._y), -1)
        self.queried = []
    def query(self, i):
        if i in self.queried:
            raise ValueError(f"candidate {i} already queried")
        self.queried.append(int(i))
        return self._y[i], self._C[i].copy()
    def __len__(self):
        return len(self._y)

def is_feasible(c, bounds):
    return all(lo <= v <= hi for v, (lo, hi) in zip(c, bounds))

def make_gp(seed):
    k = ConstantKernel(1.0, (1e-2, 1e2)) * Matern(1.0, (1e-2, 1e2), nu=2.5) \
        + WhiteKernel(1e-2, (1e-6, 1e0))
    return GaussianProcessRegressor(k, normalize_y=True, n_restarts_optimizer=0, random_state=seed)

def sobol_starts(X, n, seed):
    """Sobol points in the unit cube -> nearest unique candidates (inputs only)."""
    lo, hi = X.min(0), X.max(0)
    Xu = (X - lo) / np.where(hi > lo, hi - lo, 1)
    pts = qmc.Sobol(d=X.shape[1], scramble=True, seed=seed).random(n)
    chosen = []
    for p in pts:
        d = np.linalg.norm(Xu - p, axis=1)
        d[chosen] = np.inf
        chosen.append(int(np.argmin(d)))
    return chosen

def prob_in(mu, sd, lo, hi):
    sd = np.maximum(sd, 1e-9)
    return norm.cdf((hi - mu) / sd) - norm.cdf((lo - mu) / sd)

def expected_improvement(mu, sd, best):
    sd = np.maximum(sd, 1e-9)
    z = (mu - best) / sd
    return (mu - best) * norm.cdf(z) + sd * norm.pdf(z)

def run_campaign(X, y, C, bounds, method, budget, n_start, seed, beta=2.0):
    """Returns list of (index, y, c_vector). One GP for y + one GP per constraint.
    Score = acquisition x joint P(feasible) (constraints treated as independent)."""
    rng = np.random.default_rng(seed)
    oracle = Oracle(y, C)
    n = len(oracle)
    if method == "random":
        return [(int(i), *oracle.query(int(i))) for i in rng.permutation(n)[:budget]]
    hist = [(i, *oracle.query(i)) for i in sobol_starts(X, n_start, seed)]
    while len(hist) < budget:
        idx = [h[0] for h in hist]
        scl = StandardScaler().fit(X[idx])           # standardize on seen points only
        Xq, Xall = scl.transform(X[idx]), scl.transform(X)
        mu, sd = make_gp(seed).fit(Xq, [h[1] for h in hist]).predict(Xall, return_std=True)
        pf = np.ones(n)
        for j, (lo, hi) in enumerate(bounds):
            mc, sc = make_gp(seed).fit(Xq, [h[2][j] for h in hist]).predict(Xall, return_std=True)
            pf *= prob_in(mc, sc, lo, hi)
        feas_y = [h[1] for h in hist if is_feasible(h[2], bounds)]
        if method == "greedy":                       # exploit only
            score = np.where(pf > 0.5, mu, -np.inf)
            if not np.isfinite(score).any():
                score = pf.copy()
        elif method == "ei":
            score = expected_improvement(mu, sd, max(feas_y)) * pf if feas_y else pf.copy()
        elif method == "ucb":                        # log-penalty works for negative y
            score = mu + beta * sd + np.log(np.maximum(pf, 1e-12))
        elif method == "greedy_v2":                  # log-penalty, no pf > 0.5 gate or fallback
            score = mu + np.log(np.maximum(pf, 1e-12))
        elif method == "ei_v2":
            y_feas = np.array([is_feasible(h[2], bounds) for h in hist])
            pf_v2 = (LogisticRegression(C=0.1, max_iter=1000, random_state=seed)
                     .fit(Xq, y_feas).predict_proba(Xall)[:, 1]
                     if len(np.unique(y_feas)) == 2 else pf)
            score = expected_improvement(mu, sd, max(feas_y)) * pf_v2 if feas_y else pf_v2.copy()
        elif method == "ei_rf":
            y_feas = np.array([is_feasible(h[2], bounds) for h in hist])
            pf_rf = (RandomForestClassifier(n_estimators=30, max_depth=4, random_state=seed)
                     .fit(Xq, y_feas).predict_proba(Xall)[:, 1]
                     if len(np.unique(y_feas)) == 2 else pf)
            score = expected_improvement(mu, sd, max(feas_y)) * pf_rf if feas_y else pf_rf.copy()
        else:
            raise ValueError(method)
        score = np.nan_to_num(np.asarray(score, float), nan=-np.inf)
        score[idx] = -np.inf
        if not np.isfinite(score).any():             # e.g. greedy ran out of likely-feasible picks
            score = pf.copy(); score[idx] = -np.inf  # fall back to most-likely-feasible
        i = int(np.argmax(score))
        hist.append((i, *oracle.query(i)))
    return hist
