set -euo pipefail
python -m src.subsample

run () {   # $1 = config 이름, $2 = 결과 폴더 이름
  python -m src.run_campaign --config configs/$1.yaml
  mkdir -p results/$2
  mv results/curves.csv results/summary.csv results/$2/
  if [ -f results/best_so_far.png ]; then mv results/best_so_far.png results/$2/; fi
}
run stage1  stage1_50
run stage2  stage2
run control control_no_gap

python -m src.diagnose --config configs/stage1.yaml
python -m src.plot_success
python -m src.plot_best_so_far
python -m pytest -q tests
