import os, numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import binomtest

def proportion_confint(k, n, method="wilson", z=1.96):
    """95% Wilson score interval for k successes out of n."""
    p = k / n
    d = 1 + z**2 / n
    c = (p + z**2 / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / d
    return c - h, c + h

class _Res:
    def __init__(self, p): self.pvalue = p

def mcnemar(tab, exact=True):
    """Exact McNemar test: binomial test on discordant pairs."""
    b, c = int(tab[0][1]), int(tab[1][0])
    if b + c == 0:
        return _Res(1.0)
    return _Res(binomtest(b, b + c, 0.5).pvalue)

EXPS = {"stage1_50": "With gap constraint",
        "stage2": "6 features",
        "control_no_gap": "Without gap constraint"}
EXPS = {k: v for k, v in EXPS.items() if os.path.exists(f"results/{k}/curves.csv")}

rows = []
fig, ax = plt.subplots(figsize=(8, 4.2))
for k, (exp, label) in enumerate(EXPS.items()):
    cur = pd.read_csv(f"results/{exp}/curves.csv")
    cur["hit"] = cur["hit"].astype(str).str.lower().eq("true")
    found = cur.groupby(["method", "seed"])["hit"].any().unstack("method").astype(int)
    methods = [m for m in ["random", "greedy", "ucb", "UCB", "ei", "EI"] if m in found]
    r = found["random"].values
    for j, m in enumerate(methods):
        f = found[m].values; p = f.mean()
        lo, hi = proportion_confint(f.sum(), len(f), method="wilson")
        pval = np.nan
        if m != "random":
            tab = [[np.sum((f == 1) & (r == 1)), np.sum((f == 1) & (r == 0))],
                   [np.sum((f == 0) & (r == 1)), np.sum((f == 0) & (r == 0))]]
            pval = mcnemar(tab, exact=True).pvalue
        x = k + (j - (len(methods) - 1) / 2) * 0.2
        ax.bar(x, p, 0.2, color=f"C{j}", label=m if k == 0 else None)
        ax.errorbar(x, p, yerr=[[p - lo], [hi - p]], color="k", capsize=3)
        rows.append([exp, m, len(f), round(p, 3), round(lo, 3), round(hi, 3), pval])

ax.axhline(0.27, ls=":", c="gray", label="random expectation 0.27")
ax.set_xticks(range(len(EXPS))); ax.set_xticklabels(EXPS.values())
ax.set_ylabel("Success rate (top-3 hit found)\n95% Wilson CI over seeds")
ax.set_ylim(0, 1); ax.legend(ncol=3, fontsize=8)
plt.tight_layout(); os.makedirs("figures", exist_ok=True)
plt.savefig("figures/success_rate.png", dpi=200)
out = pd.DataFrame(rows, columns=["exp", "method", "n_seeds", "rate",
                                  "ci_lo", "ci_hi", "mcnemar_p_vs_random"])
out.to_csv("results/headline.csv", index=False)
print(out.to_string(index=False))
