"""GP surrogates, constrained acquisition, and a label-hiding Oracle."""
import numpy as np
from scipy.stats import norm, qmc
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel
from sklearn.preprocessing import StandardScaler

class Oracle:
    """Holds the hidden labels. The ONLY way to see a label is query(i)."""
    def __init__(self, y, gap):
        self._y, self._gap = np.asarray(y, float), np.asarray(gap, float)
        self.queried = []
    def query(self, i):
        if i in self.queried:
            raise ValueError(f"candidate {i} already queried")
        self.queried.append(int(i))
        return self._y[i], self._gap[i]
    def __len__(self):
        return len(self._y)

def make_gp(seed):
    k = ConstantKernel(1.0, (1e-2, 1e2)) * Matern(length_scale=1.0, length_scale_bounds=(1e-2, 1e2), nu=2.5) \
        + WhiteKernel(1e-2, (1e-6, 1e0))
    return GaussianProcessRegressor(k, normalize_y=True, n_restarts_optimizer=0, random_state=seed)

def sobol_starts(X, n, seed):
    """Sobol points in the unit cube -> nearest unique candidates."""
    lo, hi = X.min(0), X.max(0)
    Xu = (X - lo) / np.where(hi > lo, hi - lo, 1)
    pts = qmc.Sobol(d=X.shape[1], scramble=True, seed=seed).random(n)
    chosen = []
    for p in pts:
        d = np.linalg.norm(Xu - p, axis=1)
        d[chosen] = np.inf
        chosen.append(int(np.argmin(d)))
    return chosen

def prob_feasible(mu, sd, lo, hi):
    sd = np.maximum(sd, 1e-9)
    return norm.cdf((hi - mu) / sd) - norm.cdf((lo - mu) / sd)

def expected_improvement(mu, sd, best):
    sd = np.maximum(sd, 1e-9)
    z = (mu - best) / sd
    return (mu - best) * norm.cdf(z) + sd * norm.pdf(z)

def run_campaign(X, y, gap, method, budget, n_start, seed, gap_lo, gap_hi, beta=2.0):
    """Returns list of (query_index, y, gap). y = -E_hull (maximize)."""
    rng = np.random.default_rng(seed)
    oracle = Oracle(y, gap)
    n = len(oracle)
    if method == "random":
        order = rng.permutation(n)[:budget]
        return [(int(i), *oracle.query(int(i))) for i in order]
    hist = [(i, *oracle.query(i)) for i in sobol_starts(X, n_start, seed)]
    while len(hist) < budget:
        idx = [h[0] for h in hist]
        Xs = StandardScaler().fit(X[idx])          # standardize in-loop, on seen points only
        Xq, Xall = Xs.transform(X[idx]), Xs.transform(X)
        gp_y = make_gp(seed).fit(Xq, [h[1] for h in hist])
        gp_g = make_gp(seed).fit(Xq, [h[2] for h in hist])
        mu, sd = gp_y.predict(Xall, return_std=True)
        mg, sg = gp_g.predict(Xall, return_std=True)
        pf = prob_feasible(mg, sg, gap_lo, gap_hi)
        feas_y = [h[1] for h in hist if gap_lo <= h[2] <= gap_hi]
        if method == "greedy":
            # exploit only: best predicted mean among likely-feasible candidates
            score = np.where(pf > 0.5, mu, -np.inf)
            if not np.isfinite(score).any():
                score = pf
        elif method == "ei":
            score = expected_improvement(mu, sd, max(feas_y)) * pf if feas_y else pf
        elif method == "ucb":
            # UCB on the objective + log P(feasible) penalty (works for negative y)
            score = (mu + beta * sd) + np.log(np.maximum(pf, 1e-12))
        else:
            raise ValueError(method)
        score = np.asarray(score, float).copy()
        score[idx] = -np.inf
        i = int(np.argmax(score))
        hist.append((i, *oracle.query(i)))
    return hist
