"""Load the matbench_expt_gap dataset, validate it, save raw CSV, and plot gap histogram."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matminer.datasets import load_dataset


EXPECTED_ROWS = 4604
EXPECTED_COLUMNS = {"composition", "gap expt"}


def main() -> None:
    """Load matbench_expt_gap, run sanity checks, save CSV, and save band-gap histogram."""
    project_root = Path(__file__).resolve().parent.parent
    raw_dir = project_root / "data" / "raw"
    fig_dir = project_root / "figures"
    raw_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    df = load_dataset("matbench_expt_gap")

    row_count = len(df)
    columns = list(df.columns)
    print(f"Row count: {row_count:,}")
    print(f"Columns: {columns}")

    assert row_count == EXPECTED_ROWS, f"Expected {EXPECTED_ROWS} rows, got {row_count}"
    assert set(columns) == EXPECTED_COLUMNS and len(columns) == len(EXPECTED_COLUMNS), (
        f"Expected columns {sorted(EXPECTED_COLUMNS)}, got {columns}"
    )

    # Aggregate sanity checks without exposing individual material labels
    missing_counts = df.isna().sum().to_dict()
    gaps = df["gap expt"]
    zero_gap_count = int((gaps == 0).sum())
    print(
        "Sanity check — "
        f"missing: {missing_counts}, "
        f"gap min/median/max (eV): {gaps.min():.4f} / {gaps.median():.4f} / {gaps.max():.4f}, "
        f"zero-gap count: {zero_gap_count:,}"
    )

    assert all(count == 0 for count in missing_counts.values()), (
        f"Unexpected missing values: {missing_counts}"
    )
    assert (gaps >= 0).all(), "Found negative band gap values"

    raw_path = raw_dir / "matbench_expt_gap.csv"
    df.to_csv(raw_path, index=False)
    print(f"Saved raw dataset to {raw_path.relative_to(project_root)}")

    fig_path = fig_dir / "gap_hist.png"
    fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
    ax.hist(gaps, bins=50, color="#2b6cb0", edgecolor="white", linewidth=0.5)
    ax.set_title(f"Experimental Band Gap Distribution (matbench_expt_gap, n={row_count:,})")
    ax.set_xlabel("Experimental Band Gap (eV)")
    ax.set_ylabel("Count")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_path)
    plt.close(fig)
    print(f"Saved histogram to {fig_path.relative_to(project_root)}")


if __name__ == "__main__":
    main()
