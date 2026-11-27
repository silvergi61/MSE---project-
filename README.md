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
