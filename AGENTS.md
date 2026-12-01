# AGENTS.md - brief for the coding agent

## Project & Question
Retrospective (pool-based) constrained Bayesian optimization on Materials Project ABX3 halides (X = Cl/Br/I).
- **Question**: Can constrained BO find a top-3 formation-energy ABX3 halide with PBE gap 1.8-3.1 eV and E_hull <= 0.05 eV/atom in 20 of 200 queries more often than random (~27%)?
- **Pool**: `data/processed/pool.csv` (200, seed 0).
- **Budget & Starts**: 20 queries total, including 5 Sobol starts.
- **Seeds & Methods**: Seeds `0-49`. Methods: `random`, `greedy`, `EI`, `UCB(beta=2)`.
- **Baseline**: `random`, same pool, budget, and seeds.

## Metrics
- **Hit**: Top-3 `formation_energy` among feasible compounds (`band_gap` in `[1.8, 3.1]` eV and `e_above_hull` <= `0.05` eV/atom).
- **Success**: A hit found within 20 queries.
- **Primary metric**: Success rate over 50 seeds with 95% Wilson CI and paired exact McNemar vs `random`.
- **Secondary metric**: AF (censored at `B+1`).

## Hard rules (never break)
1. **Environment**: Use the conda env `mi` only; never install packages.
2. **Hidden labels**: Label columns in `data/processed/pool.csv` (`e_above_hull`, `band_gap`, `formation_energy`) stay hidden; reveal only via `Oracle.query(i)`.
3. **Tests**: `tests/` must pass (no-peeking, budget, no repeats).
4. **Execution & Configs**: Run everything with `bash run_all.sh`. Configs live in `configs/`. Run modules as `python -m src.<name>`.
5. **v1.0 freeze**: Tagged v1.0 results are final: never edit `src/bo.py`, `src/run_campaign.py`, `configs/`, `data/`, or `results/headline.csv` unless I ask.
6. **Workflow & Checks**: One step per request. Each step: print row counts + one sanity check. Run `python -m pytest -q tests` before every commit.
7. **Git**: Work only on the branch I name for the task (default: `agent-try`); never commit, push, merge, or switch branches unless I ask.
8. **Secrets & Data integrity**: Data raw in `data/raw/`; `MP_API_KEY` only in `.env` (never print or commit it). Never generate synthetic data as a fallback. Ask before deleting files.

## Layout
- `configs/`             `stage1.yaml`, `stage2.yaml`, `control.yaml`
- `src/make_configs.py`  builds `configs/` from `config_main.yaml`
- `run_all.sh`           runs subsample, campaigns, `diagnose`, `plot_success`, and `pytest -q tests`; moves `results/curves.csv` and `results/summary.csv` into `results/<exp>/`
- `src/fetch_data.py`    -> `data/raw/*.csv` (needs `MP_API_KEY`)
- `src/features.py`      -> `data/processed/pool.csv`
- `src/subsample.py`     subsamples pool to 200 (seed 0)
- `src/smoke_test.py`    -> `figures/smoke_test2.png`
- `src/bo.py`            GP surrogates, acquisition, `Oracle`
- `src/run_campaign.py`  writes `results/curves.csv` and `results/summary.csv` (`run_all.sh` then moves them to `results/<exp>/`)
- `src/diagnose.py`      -> `figures/learning_curve.png` (post-hoc, uses all labels)
- `src/plot_success.py`  -> `figures/success_rate.png` and `results/headline.csv`
- `src/plot.py`          -> `figures/best_so_far.png`
- `tests/`               no-peeking, budget, no repeats, and pool/label checks
