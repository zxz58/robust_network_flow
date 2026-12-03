"""Compare nominal and robust costs across network sizes and budgets."""

import time
from pathlib import Path

import numpy as np
import pandas as pd

from models import solve_nominal, solve_robust, worst_case_cost

from instances import generate_instance, get_gamma_values


# Solve each instance over a coarse budget grid and save summary metrics.
def run_experiment1(sizes=(20, 50, 100), seed=42):

    records = []
    all_instances = {}
    all_solutions = {}

    tol = 1e-6

    for n in sizes:

        instance = generate_instance(n=n, seed=seed)

        all_instances[n] = instance

        nodes = instance["nodes"]
        edges = instance["edges"]
        b = instance["b"]
        c = instance["c"]
        d = instance["d"]
        u = instance["u"]
        m = instance["m"]

        nominal = solve_nominal(nodes, edges, b, c, u)

        all_solutions[n] = {"nominal": nominal, "robust": {}}

        z_nominal = nominal["objective"]

        print(f"\nNetwork n={n}, m={m}")
        print(f"Nominal objective: {z_nominal:.4f}")

        for gamma in get_gamma_values(m):

            start = time.perf_counter()

            robust = solve_robust(nodes, edges, b, c, d, u, gamma)

            runtime = time.perf_counter() - start

            all_solutions[n]["robust"][gamma] = robust

            wc_nominal = worst_case_cost(nominal["flow"], c, d, gamma)

            wc_robust = worst_case_cost(robust["flow"], c, d, gamma)

            # Independent validation
            assert np.isclose(robust["objective"], wc_robust, atol=tol, rtol=1e-8)

            # Robust solution must not have
            # a worse worst-case objective
            assert wc_robust <= wc_nominal + tol

            # Nominal solution minimizes nominal cost
            assert robust["nominal_cost"] >= z_nominal - tol

            active_arcs = sum(value > tol for value in robust["flow"].values())

            records.append(
                {
                    "n": n,
                    "m": m,
                    "gamma": gamma,
                    "relative_gamma": gamma / m,
                    "nominal_objective": z_nominal,
                    "robust_objective": robust["objective"],
                    "robust_nominal_cost": robust["nominal_cost"],
                    "protection_cost": robust["protection_cost"],
                    "nominal_worst_case": wc_nominal,
                    "p": robust["p"],
                    "active_arcs": active_arcs,
                    "price_of_robustness_pct": 100
                    * (robust["objective"] / z_nominal - 1),
                    "worst_case_saving_pct": 100 * (1 - wc_robust / wc_nominal),
                    "runtime_sec": runtime,
                }
            )

            print(
                f"Gamma={gamma:8.2f} | "
                f"Robust={wc_robust:10.4f} | "
                f"Nominal WC={wc_nominal:10.4f}"
            )

    results = pd.DataFrame(records)

    Path("results").mkdir(exist_ok=True)

    results.to_csv("results/experiment1.csv", index=False)

    return results, all_instances, all_solutions


# Check monotonicity, concavity, and the zero-budget endpoint.
def validate_theoretical_properties(results, tol=1e-6):

    for n, group in results.groupby("n"):

        group = group.sort_values("gamma")

        gamma = group["gamma"].to_numpy()
        z = group["robust_objective"].to_numpy()

        # 1. Monotonicity
        assert np.all(np.diff(z) >= -tol), f"Monotonicity failed for n={n}"

        # 2. Concavity
        slopes = np.diff(z) / np.diff(gamma)

        assert np.all(np.diff(slopes) <= tol), f"Concavity failed for n={n}"

        # 3. Gamma = 0
        assert np.isclose(z[0], group["nominal_objective"].iloc[0], atol=tol)

        print(f"n={n}: " "Monotonicity, concavity, " "and nominal endpoint passed.")


if __name__ == "__main__":

    results, instances, solutions = run_experiment1()

    validate_theoretical_properties(results)

    print(results.to_string(index=False))
