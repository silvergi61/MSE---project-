"""Plot best-feasible-so-far curves (count >= 5) and write results/final_best_fe.csv."""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

EXPS = {
    "stage1_50": "With gap constraint (1.8-3.1 eV)",
    "control_no_gap": "Without gap constraint",
}
METHOD_ORDER = ["random", "greedy", "ucb", "ei"]
MIN_SEEDS_FOR_CURVE = 5
FINAL_QUERY = 20


def ordered_methods(present):
    """Return methods in canonical display order."""
    ordered = [m for m in METHOD_ORDER if m in present]
    return ordered + [m for m in present if m not in ordered]


def summarize_curve(df_method):
    """Compute per-step count, mean, and std of best_feasible_fe over non-NaN seeds."""
    grouped = df_method.groupby("n_query")["best_feasible_fe"]
    stats = pd.DataFrame({
        "count": grouped.apply(lambda s: int(s.notna().sum())),
        "mean": grouped.mean(),
        "std": grouped.std(ddof=1),
    }).sort_index()
    return stats


def plot_experiment(df, exp, title):
    """Plot mean ± std (where count >= 5) and feasible-seed count for one experiment."""
    methods = ordered_methods(df["method"].unique())
    n_seeds = df[df["n_query"] == FINAL_QUERY].groupby("method")["seed"].nunique().max()

    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1, figsize=(7.5, 5.2), sharex=True, gridspec_kw={"height_ratios": [3, 1], "hspace": 0.12}
    )

    for j, m in enumerate(methods):
        color = f"C{j}"
        stats = summarize_curve(df[df["method"] == m])
        q = stats.index.to_numpy()
        mask = stats["count"].to_numpy() >= MIN_SEEDS_FOR_CURVE
        mean_m = np.where(mask, stats["mean"].to_numpy(), np.nan)
        std_m = np.where(mask, stats["std"].to_numpy(), np.nan)

        ax_top.plot(q, mean_m, color=color, marker="o", markersize=3, lw=1.8, label=m)
        ax_top.fill_between(q, mean_m - std_m, mean_m + std_m, where=mask, color=color, alpha=0.15)
        ax_bot.plot(q, stats["count"].to_numpy(), color=color, lw=1.5)

    ax_top.set_title(f"{title} (mean ± std shown where n ≥ {MIN_SEEDS_FOR_CURVE})")
    ax_top.set_ylabel("Best feasible formation energy\n(eV/atom, lower is better)")
    ax_top.legend(ncol=len(methods), fontsize=9, loc="upper right")
    ax_top.grid(alpha=0.25)

    ax_bot.axhline(MIN_SEEDS_FOR_CURVE, ls=":", color="gray", lw=0.9)
    ax_bot.set_ylim(0, n_seeds * 1.05)
    ax_bot.set_ylabel("Feasible seeds")
    ax_bot.set_xlabel("Query number (n_query)")
    ax_bot.set_xticks(range(1, FINAL_QUERY + 1))
    ax_bot.set_xlim(0.5, FINAL_QUERY + 0.5)
    ax_bot.grid(alpha=0.25)

    os.makedirs("figures", exist_ok=True)
    out_fig = f"figures/best_so_far_{exp}.png"
    fig.tight_layout()
    fig.savefig(out_fig, dpi=200)
    plt.close(fig)
    print(f"saved {out_fig}")


def collect_final_rows(df, exp):
    """Aggregate best_feasible_fe at n_query == 20 per method."""
    q20 = df[df["n_query"] == FINAL_QUERY]
    rows = []
    for m in ordered_methods(q20["method"].unique()):
        vals = q20[q20["method"] == m]["best_feasible_fe"]
        valid = vals.dropna()
        rows.append({
            "exp": exp,
            "method": m,
            "n_seeds": int(len(vals)),
            "n_no_feasible": int(vals.isna().sum()),
            "mean_best_fe": float(valid.mean()) if len(valid) else np.nan,
            "std_best_fe": float(valid.std(ddof=1)) if len(valid) >= 2 else np.nan,
        })
    return rows


def check_against_summary(out_df):
    """Compare final_best_fe.csv against each experiment's summary.csv without modifying files."""
    diffs = []
    for exp in out_df["exp"].unique():
        summ_path = f"results/{exp}/summary.csv"
        if not os.path.exists(summ_path):
            continue
        summ = pd.read_csv(summ_path, header=[0, 1], index_col=0)
        sub = out_df[out_df["exp"] == exp]
        for _, row in sub.iterrows():
            m = row["method"]
            s_mean = float(summ.loc[m, ("final_best_fe", "mean")])
            s_std = float(summ.loc[m, ("final_best_fe", "std")])
            if not (np.isclose(row["mean_best_fe"], s_mean, rtol=1e-12, atol=1e-12)
                    and np.isclose(row["std_best_fe"], s_std, rtol=1e-12, atol=1e-12)):
                diffs.append(
                    f"{exp}/{m}: final_best_fe=({row['mean_best_fe']}, {row['std_best_fe']}) "
                    f"vs summary=({s_mean}, {s_std})"
                )
    if diffs:
        print("MISMATCH vs summary.csv:")
        for d in diffs:
            print(" ", d)
    else:
        print("Sanity check: mean_best_fe and std_best_fe match summary.csv for all exp/method rows.")


def main():
    final_rows = []
    for exp, title in EXPS.items():
        path = f"results/{exp}/curves.csv"
        df = pd.read_csv(path, usecols=["method", "seed", "n_query", "best_feasible_fe"])
        print(f"read {path}: {len(df)} rows")
        plot_experiment(df, exp, title)
        final_rows.extend(collect_final_rows(df, exp))

    out_df = pd.DataFrame(final_rows)
    os.makedirs("results", exist_ok=True)
    out_csv = "results/final_best_fe.csv"
    out_df.to_csv(out_csv, index=False)
    print(f"wrote {out_csv}: {len(out_df)} rows")
    check_against_summary(out_df)


if __name__ == "__main__":
    main()
