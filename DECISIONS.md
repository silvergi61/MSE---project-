# DECISIONS.md
Each line: decision | alternative | why

- Target = min formation energy (eV/atom) | min E_hull | E_hull piles up at 0 (smoke test: ~160/267 at 0), so "most stable" was not resolvable; formation energy is continuous
- Constraint 1 = PBE gap in [1.8, 3.1] eV | HSE gap | only PBE available for whole pool; PBE underestimates (limitation, A9)
- Constraint 2 = E_hull <= 0.05 eV/atom | E_hull = 0 only | allows near-hull, likely synthesizable phases
- Success = any of top-3 feasible by formation energy | E_hull = 0 & in window | old rule had 26 hits (9.7%) -> random finds it trivially
- Pool = MP ABX3, X in {Cl,Br,I}, one row per formula (lowest E_hull polymorph): 267 | add F / other stoichiometries | keep topic = halide perovskite emitters
- Budget = 26 (10% of 267), n_start = 5 | 10 starts | with 26 queries, 10 starts would leave only 16 BO steps
- Surrogate = GP Matern 5/2 + white noise, one per objective/constraint | random forest | uncertainty for EI and P(feasible)

## Pool size 200
Choice: 200 of 267, stratified by halide, seed 0. Alternative: all 267. Why: course-wide rule for fairness; stratifying keeps the Cl/Br/I mix.

## Feature reduction (stage2)
Choice: tested 6 physical features. Alternative: all features. Why: test whether dimension blocks the GP. Result: no gain (EI 0.22 vs 0.18), hypothesis rejected; main run keeps all features.

## Control without gap constraint
Choice: same pool, budget, seeds, gap bounds [-1, 100]. Why: isolate the constraint as the cause. Result: EI 0.70 vs random 0.28.

## Primary metric = success rate
Choice: fraction of seeds that find a top-3 hit, 95% Wilson CI, paired McNemar vs random. Alternative: AF. Why: with budget 20 most failed seeds are censored at B+1, which pulls AF toward 1; success rate has no censoring.

## Surrogate and starts
GP, Matern 5/2 + WhiteKernel, hyperparameters refit by maximum marginal likelihood each iteration on queried points only. Alternative: random forest (cruder uncertainty for EI). 5 Sobol starts = 25% of budget: fewer makes the GP fit unstable, more leaves too few BO steps.

## UCB beta = 2
Conventional ~95% upper bound; not tuned, to avoid peeking at results.
