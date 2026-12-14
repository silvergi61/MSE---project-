# Constrained BO for Stable, Visible-Emitting ABX3 Halide Perovskites

**Question:** Within a 20-query budget out of a 200-candidate (96% lead-free) ABX3 halide perovskite pool (5 scrambled Sobol starts, 50 paired seeds), can constrained Bayesian optimization find at least one top-3 lowest formation-energy host satisfying both `1.8 <= E_g <= 3.1 eV` and `E_hull <= 0.05 eV/atom` significantly more often than random search?

---

## Post-submission correction (base: b6b04cc)

Slide 4: GP-UCB 18% (9/50), Greedy 2% (1/50), not 14% each. GP-EI 18%, Logistic EI 20%, Random 28%. No archived results were edited. See [audit notes](SUPPLEMENT.md).

From the repository root, in the project environment, run `python run_supplement.py` **before** regenerating the original results. This checks the archived logs, reruns two baselines and two ablations, computes exact paired tests, and generates `audit_output/slide4.png` and `audit_output/r2.png`. Reference outputs and package versions are in `audit_reference/`. `bash run_all.sh` regenerates the original outputs in place and then runs the supplement; use a separate clean checkout for that workflow.

## Reproduce (No API key needed — recommended)

The deduplicated pool (`data/processed/pool_full.csv` and `data/processed/pool.csv`, 200 of 267 Materials Project ABX3 halides, stratified by halide, seed 0) is committed in this repository.

```bash
conda env create -f environment.yml
conda activate mi
bash run_all.sh
```

Main outputs:
- `results/stage1_50/summary.csv` & `curves.csv` (21D baselines: Random, Greedy, GP-EI, UCB; Logistic `ei_v2` is in `results/stage1_50_v3/`)
- `results/control_no_gap/summary.csv` (diagnostic control removing the band-gap constraint)
- `results/stage1_50_v5_rf_crys/summary.csv` & `curves.csv` (**Final improved BO: `ei_rf` + 30D crystal/valence features, Dev seeds 0–49**)
- `results/stage1_50_v5_rf_crys_holdout/summary.csv` & `curves.csv` (**Untouched Holdout validation, seeds 50–99**)
- `figures/` (all benchmark curves and diagnostic plots)

Unit tests (including no-peeking Oracle verification):
```bash
pytest tests/
```

---

## Headline Results (200-Candidate Pool, 20 Queries, 5 Sobol Starts)

Success = finding any top-3 feasible lowest-formation-energy compound (`CsSnCl3`, `RbSnCl3`, `CsGeCl3` — all Pb-free) within 20 queries.

| Step / Setting | Seeds | Random | Standard GP-EI | Logistic `ei_v2` | **RF `ei_rf` (dimension per row)** | Paired McNemar *p* vs. Random |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Step 1–2:** 21D Baselines (full 2 constraints) | 0–49 | 28% | 18% | 20% | — | — |
| **Step 3:** Diagnostic Control (no band-gap constraint) | 0–49 | 28% | 70% | 94% | — | *(non-visible `CsSrCl3`, 5.32 eV)* |
| **Step 4:** Ablation — GP-EI + 30D features | 0–49 | 28% | 18% | — | — | — |
| **Step 4:** Ablation — RF `ei_rf` (21D features) | 0–49 | 28% | — | — | 40% | — |
| **Step 4 (Main):** **RF `ei_rf` + 30D (+Crystal & B-valence)** | **0–49** | **28%** | — | — | **56%** | **0.0125** |
| **Step 5 (Holdout):** **Untouched Holdout Validation** | **50–99** | **26%** | — | — | **46%** | **0.0414** |
| **Pooled 100 Seeds (Dev + Holdout)** | **0–99** | **27%** | — | — | **51%** | **0.0007** |

### Key Takeaways
1. **Separate GP diagnostic (Slide 5a):** At N=20 over 10 random splits, mean held-out R² was 0.53 for formation energy, 0.20 for energy above hull and -0.12 for band gap. This is not the campaign GP configuration. It supersedes the unverified early estimates of 0.21 and -0.18.
2. **What fixed it (56% Dev / 46% Holdout):** Pairing a shallow nonlinear **Random Forest** feasibility classifier (`ei_rf`) with **9 physics features** (7 crystal-system one-hot + B-site valence & p-block flag, capturing B–X orbital overlap and octahedral symmetry) doubles random search and generalizes to 50 unseen holdout seeds.
3. **Scope:** Claims are scoped strictly to static 200-entry bulk DFT-PBE pre-screening; practical stretchable PeLEDs require HSE06/GW re-ranking, defect/PLQY proxies, and film-level synthesis.

---

## Repository Structure

```text
.
├── configs/                 # Experiment YAML configs (baselines, control, v5 RF+30D dev & holdout)
├── data/processed/          # Frozen 200-candidate stratified pool (pool.csv, pool_full.csv)
├── src/                     # Oracle, feature builder (21D -> 30D), GP/Logistic/RF surrogates, BO loop
├── tests/                   # Unit tests including no-peeking Oracle checks
├── results/                 # Reproducible CSV curves and summaries for all experiments
├── figures/                 # Generated benchmark and diagnostic figures
├── environment.yml          # Conda environment specification
├── run_all.sh               # One-command full reproduction script
├── DECISIONS.md             # Chronological engineering decision log
└── README.md                # Project overview and headline results
```

---

## Optional: Re-fetch Raw Data from Materials Project (Requires API key)

```bash
cp .env.example .env          # add your MP_API_KEY inside .env
python -m src.fetch_data      # -> data/raw/mp_halide_abx3.csv
python -m src.features        # -> data/processed/pool_full.csv
```
