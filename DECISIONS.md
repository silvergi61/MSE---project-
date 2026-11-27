# DECISIONS.md
Each line: decision | alternative | why

- Target = min formation energy (eV/atom) | min E_hull | E_hull piles up at 0 (smoke test: ~160/267 at 0), so "most stable" was not resolvable; formation energy is continuous
- Constraint 1 = PBE gap in [1.8, 3.1] eV | HSE gap | only PBE available for whole pool; PBE underestimates (limitation, A9)
- Constraint 2 = E_hull <= 0.05 eV/atom | E_hull = 0 only | allows near-hull, likely synthesizable phases
- Success = any of top-3 feasible by formation energy | E_hull = 0 & in window | old rule had 26 hits (9.7%) -> random finds it trivially
- Pool = MP ABX3, X in {Cl,Br,I}, one row per formula (lowest E_hull polymorph): 267 | add F / other stoichiometries | keep topic = halide perovskite emitters
- Budget = 26 (10% of 267), n_start = 5 | 10 starts | with 26 queries, 10 starts would leave only 16 BO steps
- Surrogate = GP Matern 5/2 + white noise, one per objective/constraint | random forest | uncertainty for EI and P(feasible)
