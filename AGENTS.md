# Project: Materials Informatics Bayesian Optimization
Python: conda env mi only; never install outside it.
Data: raw in data/raw/; API keys only in .env.
Labels stay hidden; reveal one only through a query.
Budget, seeds, starting points in config.yaml.
Each step: print row counts + one sanity check.
Never generate synthetic data as a fallback.
Ask before deleting files.


# AGENTS.md - brief for the coding agent

## Project
Retrospective (pool-based) constrained Bayesian optimization.
Find the most thermodynamically stable halide perovskite (ABX3, X = Cl/Br/I)
whose band gap lies in the visible-emission window (config.yaml).

## Hard rules (never break)
1. Oracle = data/processed/pool.csv. Labels (e_above_hull, band_gap) are hidden.
   The algorithm may read a label ONLY through `Oracle.query(i)`.
2. Budget = min(150, 10% of pool if pool < 1500), starting points included.
3. Every BO method is compared to random search on the same pool, budget, seeds.
4. All numbers (budget, window, seeds) come from config.yaml. No magic numbers.
5. Never print or commit the MP API key. It lives only in .env.
6. One step per request. Run tests (`pytest -q`) before every commit.

## Layout
src/fetch_data.py  -> data/raw/*.csv     (needs MP_API_KEY)
src/features.py    -> data/processed/pool.csv
src/smoke_test.py  -> figures/hist_*.png
src/bo.py          GP surrogates, acquisition, Oracle
src/run_campaign.py-> results/curves.csv, results/summary.csv
src/plot.py        -> figures/best_so_far.png, figures/infeasible.png
