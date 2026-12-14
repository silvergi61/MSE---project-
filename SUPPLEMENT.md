# Post-submission audit of b6b04cc
Copy the six Python files beside run_all.sh. In the project environment run `python run_supplement.py`. Outputs go to audit_output; reference files are in audit_reference. No original results are edited. Use the frozen CSVs before running any commands that regenerate them.

Stage 1 correction: archived UCB 9/50 and Greedy 1/50, not 14% each. See rates.csv for fresh reruns. Fresh jobs: these two methods and GP-30D / RF-21D ablations. Other campaign metrics are reconstructed from archived query indices. Best energy ignores seeds without feasible hits, hit rates include them. Exact two-sided McNemar uses paired discordant counts; pooled is descriptive. Holdout is seeds, not new compounds.

Slide 5a is a separate offline diagnostic, not src.bo.make_gp or src.diagnose. 10 permutations, seeds 0-9, unnormalized targets, one restart. At N=20 use 0.53 / 0.20 / -0.12 (formation / hull / gap); earlier README estimates are not verified. r2.png is a new rendering, not the original artwork. Results can depend on package versions.

Slide 4: `plot_slide4.py` uses logged 20-query hit flags and the per-query sample mean and SD over finite best energies. Random is a permutation, not a Sobol start.
