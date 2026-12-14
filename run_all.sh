set -euo pipefail
python -m src.subsample

run () {   # $1 = config name, $2 = result folder
  python -m src.run_campaign --config configs/$1.yaml
  mkdir -p results/$2
  mv results/curves.csv results/summary.csv results/$2/
  if [ -f results/best_so_far.png ]; then mv results/best_so_far.png results/$2/; fi
}
run stage1  stage1_50
run stage2  stage2
run control control_no_gap

# Additional iterations (v2/v3 logistic pf, n_start=10 negative result, holdout seeds 50-99)
mkdir -p results/stage1_50_v2 results/stage1_50_v3 results/stage1_50_v4_ns10 \
         results/control_no_gap_v2 results/control_no_gap_v3 results/control_no_gap_v3_holdout
python -m src.run_campaign --config configs/stage1_v2.yaml
python -m src.run_campaign --config configs/stage1_v3.yaml
python -m src.run_campaign --config configs/stage1_v4_ns10.yaml
python -m src.run_campaign --config configs/control_v2.yaml
python -m src.run_campaign --config configs/control_v3.yaml
python -m src.run_campaign --config configs/control_v3_holdout.yaml

python -m src.diagnose --config configs/stage1.yaml
python -m src.plot_success
python -m src.plot_best_so_far
python -m src.run_campaign --config configs/stage1_v5_rf_crys.yaml
python -m src.run_campaign --config configs/stage1_v5_rf_crys_holdout.yaml
python run_supplement.py
python -m pytest -q tests
