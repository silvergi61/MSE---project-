"""Step 1: download ABX3 halides (X = Cl, Br, I) from Materials Project.
Run:  python -m src.fetch_data
Needs MP_API_KEY in .env (never commit it)."""
import os, yaml, pandas as pd
from dotenv import load_dotenv
from mp_api.client import MPRester
from pymatgen.core import Composition

def main():
    load_dotenv()
    key = os.getenv("MP_API_KEY")
    assert key, "MP_API_KEY not found. Create .env from .env.example"
    cfg = yaml.safe_load(open("config.yaml"))
    rows = []
    with MPRester(key) as mpr:
        for X in cfg["data"]["halides"]:
            docs = mpr.materials.summary.search(
                elements=[X], num_elements=(3, 3),
                fields=["material_id", "formula_pretty", "composition_reduced",
                        "energy_above_hull", "band_gap", "formation_energy_per_atom",
                        "is_stable", "symmetry"])
            for d in docs:
                comp = Composition(d.composition_reduced)
                amts = sorted(comp.get_el_amt_dict().values())
                # keep exactly A1 B1 X3 stoichiometry
                if amts != [1.0, 1.0, 3.0] or comp[X] != 3:
                    continue
                rows.append(dict(material_id=str(d.material_id), formula=d.formula_pretty,
                                 halide=X, e_above_hull=d.energy_above_hull,
                                 band_gap=d.band_gap,
                                 formation_energy=d.formation_energy_per_atom,
                                 is_stable=d.is_stable,
                                 crystal_system=str(d.symmetry.crystal_system) if d.symmetry else None))
            print(f"{X}: total so far {len(rows)}")
    df = pd.DataFrame(rows)
    os.makedirs("data/raw", exist_ok=True)
    df.to_csv(cfg["data"]["raw_csv"], index=False)
    print(f"saved {len(df)} rows (all polymorphs) -> {cfg['data']['raw_csv']}")

if __name__ == "__main__":
    main()
