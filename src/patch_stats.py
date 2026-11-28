f = "src/plot_success.py"
s = open(f).read()
old = ("from statsmodels.stats.proportion import proportion_confint\n"
       "from statsmodels.stats.contingency_tables import mcnemar\n")
new = '''from scipy.stats import binomtest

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
'''
assert old in s, "import lines not found"
s = s.replace(old, new)
# numpy import must come before the helper functions
s = s.replace("import os, numpy as np, pandas as pd, matplotlib.pyplot as plt\n", "", 1)
s = "import os, numpy as np, pandas as pd, matplotlib.pyplot as plt\n" + s
open(f, "w").write(s)
print("patched")
