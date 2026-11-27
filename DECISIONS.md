# DECISIONS.md
Each line: decision | alternative | why

- Target = min E_hull | max formation energy | E_hull measures decomposition stability directly
- Constraint = PBE gap in [1.8, 3.1] eV | HSE gap | only PBE is available for the whole pool; PBE underestimates (limitation, A9)
- Pool = MP ABX3, X in {Cl,Br,I}, one row per formula (lowest E_hull polymorph) | keep all polymorphs | a "candidate" is a composition
- Surrogate = GP, Matern 5/2 + white noise, refit every query | random forest | gives calibrated-ish uncertainty for EI
- Starts = 10 Sobol points mapped to nearest candidates | random | spread over feature space
