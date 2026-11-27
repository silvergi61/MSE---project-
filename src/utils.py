LABEL_AND_META = {"material_id", "formula", "halide", "e_above_hull", "band_gap",
                  "formation_energy", "is_stable", "crystal_system", "A", "B", "Xs"}

def feature_columns(pool):
    """Numeric input columns only. Labels are never features."""
    return [c for c in pool.columns if c not in LABEL_AND_META]
