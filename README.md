# Constrained BO for stable, visible-emitting halide perovskites

Question: Can constrained Bayesian optimization find the most stable ABX3 halide
perovskite (lowest E_hull) with a PBE gap in 1.8-3.1 eV in fewer queries than random search?

## Reproduce
```bash
conda env create -f environment.yml
conda activate mi
cp .env.example .env          # then put your MP API key inside .env
python -m src.fetch_data      # -> data/raw/mp_halide_abx3.csv
python -m src.features        # -> data/processed/pool.csv
python -m src.smoke_test      # -> figures/smoke_test.png
pytest -q
python -m src.run_campaign    # -> results/curves.csv, results/summary.csv
python -m src.plot            # -> figures/best_so_far.png
```
All settings (window, budget, seeds) are in `config.yaml`.

## Reproduce (no API key needed)
    conda env create -f environment.yml -n mi && conda activate mi
    bash run_all.sh
Outputs: results/headline.csv, figures/success_rate.png, results/<exp>/curves.csv.
Pool: data/processed/pool.csv (200 of 267 Materials Project ABX3 halides, seed 0, halide ratio kept).

## Headline (budget 20 of 200, 5 Sobol starts, seeds 0-49, 95% Wilson CI)
| Setting | random | EI |
|---|---|---|
| With gap constraint (1.8-3.1 eV) | 0.28 [0.17, 0.42] | 0.18 [0.10, 0.31] |
| Without gap constraint | 0.28 [0.17, 0.42] | 0.70 [0.56, 0.81] |
Success = a top-3 feasible formation-energy compound found within 20 queries.
Rerunning run_all.sh reproduces results/headline.csv exactly.
