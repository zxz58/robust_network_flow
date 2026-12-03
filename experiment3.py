"""Evaluate nominal and robust flows on paired sampled cost scenarios."""

from pathlib import Path

import numpy as np
import pandas as pd

from scenarios import sample_sparse, sample_diffuse, validate_scenarios

from models import worst_case_cost


# Use shared scenarios for each nominal/robust comparison.
def run_experiment3(
    instances,
    solutions,
    n_scenarios=200,
    seed=2026,
    methods=("sparse", "diffuse"),
    tol=1e-6,
):

    records = []
    scenario_records = []

    for n, instance in instances.items():

        edges = instance["edges"]
        m = instance["m"]

        c = np.array([instance["c"][e] for e in edges])

        d = np.array([instance["d"][e] for e in edges])

        nominal = solutions[n]["nominal"]

        xn = np.array([nominal["flow"][e] for e in edges])

        for gamma, robust in sorted(solutions[n]["robust"].items()):

            xr = np.array([robust["flow"][e] for e in edges])

            for method in methods:

                method_id = {"sparse": 0, "diffuse": 1}[method]

                rng = np.random.default_rng(
                    np.random.SeedSequence([seed, n, method_id])
                )

                if method == "sparse":

                    zeta = sample_sparse(m, gamma, n_scenarios, rng)

                elif method == "diffuse":

                    zeta = sample_diffuse(m, gamma, n_scenarios, rng)

                else:
                    raise ValueError(method)

                validate_scenarios(zeta, gamma)

                # Realized cost matrix:
                # n_scenarios x m
                realized_cost = c[None, :] + zeta * d[None, :]

                # Paired evaluations
                cn = realized_cost @ xn
                cr = realized_cost @ xr

                difference = cr - cn

                percentage_gap = 100 * difference / cn

                wins = difference < -tol
                ties = np.abs(difference) <= tol
                losses = difference > tol

                wc_nominal = worst_case_cost(
                    nominal["flow"], instance["c"], instance["d"], gamma
                )

                # Verify worst-case guarantees
                assert np.all(cr <= robust["objective"] + tol)

                assert np.all(cn <= wc_nominal + tol)

                records.append(
                    {
                        "n": n,
                        "m": m,
                        "gamma": gamma,
                        "relative_gamma": gamma / m,
                        "method": method,
                        "n_scenarios": n_scenarios,
                        "mean_nominal_cost": cn.mean(),
                        "mean_robust_cost": cr.mean(),
                        "win_rate": wins.mean(),
                        "tie_rate": ties.mean(),
                        "loss_rate": losses.mean(),
                        "mean_gap_pct": percentage_gap.mean(),
                        "sd_nominal": cn.std(ddof=1),
                        "sd_robust": cr.std(ddof=1),
                        "p95_nominal": np.quantile(cn, 0.95),
                        "p95_robust": np.quantile(cr, 0.95),
                        "mean_budget_used": zeta.sum(axis=1).mean(),
                    }
                )

                for k in range(n_scenarios):

                    scenario_records.append(
                        {
                            "n": n,
                            "gamma": gamma,
                            "method": method,
                            "scenario": k,
                            "nominal_cost": cn[k],
                            "robust_cost": cr[k],
                            "gap_pct": percentage_gap[k],
                        }
                    )

    results = pd.DataFrame(records)

    scenario_results = pd.DataFrame(scenario_records)

    Path("results").mkdir(exist_ok=True)

    results.to_csv("results/experiment3.csv", index=False)

    scenario_results.to_csv("results/experiment3_scenarios.csv", index=False)

    return results, scenario_results
