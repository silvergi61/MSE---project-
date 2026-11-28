set -euo pipefail
python src/subsample.py
for c in stage1 stage2 control; do
  python src/run_campaign.py --config configs/$c.yaml
done
python src/diagnose.py --config configs/stage1.yaml
python src/plot_success.py
python -m pytest -q tests
