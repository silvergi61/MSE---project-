"""Make a fixed 200-candidate pool, stratified by halide.  Run: python -m src.subsample"""
import pandas as pd

N, SEED = 200, 0
pool = pd.read_csv("data/processed/pool_full.csv")

# how many to take from each halide: keep the original ratio, total exactly N
counts = pool["halide"].value_counts()
quota = (counts * N / len(pool)).astype(int)
leftover = N - quota.sum()
remainder = (counts * N / len(pool)) - quota
for h in remainder.sort_values(ascending=False).index[:leftover]:
    quota[h] += 1

parts = [pool[pool["halide"] == h].sample(int(q), random_state=SEED) for h, q in quota.items()]
sub = pd.concat(parts).sample(frac=1, random_state=SEED).reset_index(drop=True)
sub.to_csv("data/processed/pool.csv", index=False)
print(f"full {len(pool)} -> pool {len(sub)}", sub["halide"].value_counts().to_dict())
