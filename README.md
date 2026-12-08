# Constrained BO for Stable, Visible-Emitting ABX3 Halide Perovskites

**Question:** Within 20 queries out of a 200-candidate lead-free ABX3 halide perovskite pool (5 Sobol starts, 50 seeds), can constrained Bayesian optimization find a top-3 lowest formation-energy host satisfying both `1.8 <= E_g <= 3.1 eV` and `E_hull <= 0.05 eV/atom` significantly more often than random search?

## Reproduce (No API key needed — recommended)
The deduplicated pool (`data/processed/pool_full.csv` and `data/processed/pool.csv`, 200 of 267 Materials Project ABX3 halides, stratified by halide, seed 0) is committed in this repository.

```bash
conda env create -f environment.yml
conda activate mi
bash run_all.sh
```

Outputs: `results/headline.csv`, `results/<exp>/summary.csv`, `figures/success_rate.png`, `figures/best_so_far_*.png`, `figures/learning_curve.png`.

## Headline Results (200-pool, 20 queries, 5 Sobol starts, 95% Wilson CI)
| Setting | Seeds | Random | EI | EI v2 (Logistic pf) |
|---|---|---|---|---|
| Stage 1: With gap constraint (1.8-3.1 eV) | 0-49 | 0.28 [0.18, 0.42] | 0.18 [0.10, 0.31] | 0.20 |
| Stage 2: Reduced 6 features | 0-49 | 0.28 [0.18, 0.42] | 0.22 [0.13, 0.35] | — |
| Control: Without gap constraint | 0-49 | 0.28 [0.18, 0.42] | 0.70 [0.56, 0.81] | 0.94 |
| Control Holdout (unseen seeds) | 50-99 | 0.22 | 0.62 | 1.00 |

Success = finding any top-3 feasible formation-energy compound within 20 queries.

## Optional: Re-fetch Raw Data from Materials Project (Requires API key)
```bash
cp .env.example .env          # add your MP_API_KEY inside .env
python -m src.fetch_data      # -> data/raw/mp_halide_abx3.csv
python -m src.features        # -> data/processed/pool_full.csv
```
