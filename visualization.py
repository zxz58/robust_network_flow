"""Plot summary figures for the network flow experiments."""

from pathlib import Path

import matplotlib.pyplot as plt


# Plot robust cost beside the nominal flow's worst-case cost.
def plot_experiment1(results):

    Path("figures").mkdir(exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))

    for ax, (n, group) in zip(axes, results.groupby("n")):

        group = group.sort_values("gamma")

        ax.plot(
            group["gamma"], group["robust_objective"], "o-", label="Robust optimal cost"
        )

        ax.plot(
            group["gamma"],
            group["nominal_worst_case"],
            "s--",
            label="Nominal worst-case cost",
        )

        ax.axhline(
            group["nominal_objective"].iloc[0],
            linestyle=":",
            label="Nominal optimal cost",
        )

        ax.set_title(f"n = {n}, m = {group['m'].iloc[0]}")

        ax.set_xlabel(r"Uncertainty budget $\Gamma$")

        ax.set_ylabel("Cost")
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8)

    fig.tight_layout()

    fig.savefig("figures/figure1_robustness_curve.pdf", bbox_inches="tight")

    plt.show()


# Plot paired scenario outcomes for one sampling method.
def plot_experiment3(results, method="sparse"):

    Path("figures").mkdir(exist_ok=True)

    data = results[results["method"] == method]
    sizes = sorted(data["n"].unique())

    fig, axes = plt.subplots(
        3, len(sizes), figsize=(5 * len(sizes), 10), sharex="col", squeeze=False
    )

    for j, n in enumerate(sizes):

        g = data[data["n"] == n].sort_values("gamma")

        gamma = g["gamma"].to_numpy()

        # Symmetric log scale preserves Gamma=0
        # while making small budgets visible.
        for ax in axes[:, j]:
            ax.set_xscale("symlog", linthresh=1)
            ax.grid(alpha=0.25)

        # Row 1: Mean cost
        axes[0, j].plot(gamma, g["mean_nominal_cost"], "o--", label="Nominal")

        axes[0, j].plot(gamma, g["mean_robust_cost"], "s-", label="Robust")

        axes[0, j].set_title(f"n={n}, m={g['m'].iloc[0]}")

        # Row 2: Win rate
        axes[1, j].plot(gamma, 100 * g["win_rate"], "o-")

        axes[1, j].axhline(50, linestyle=":", color="gray")

        axes[1, j].set_ylim(-5, 105)

        # Row 3: Mean percentage gap
        axes[2, j].plot(gamma, g["mean_gap_pct"], "o-")

        axes[2, j].axhline(0, linestyle=":", color="gray")

        axes[2, j].set_xlabel(r"Uncertainty budget $\Gamma$")

    # Common y-axis limits for percentage cost gap
    gap_min = min(0, results["mean_gap_pct"].min())
    gap_max = max(0, results["mean_gap_pct"].max())

    padding = 0.05 * (gap_max - gap_min)

    for ax in axes[1, :]:
        ax.set_ylim(-5, 105)
        ax.set_yticks([0, 25, 50, 75, 100])

    for ax in axes[2, :]:
        ax.set_ylim(gap_min - padding, gap_max + padding)

    axes[0, 0].set_ylabel("Mean realized cost")
    axes[1, 0].set_ylabel("Robust win rate (%)")
    axes[2, 0].set_ylabel("Mean cost gap (%)")

    axes[0, 0].legend()

    fig.tight_layout()

    fig.savefig(f"figures/experiment3_{method}.pdf", bbox_inches="tight")

    plt.show()
