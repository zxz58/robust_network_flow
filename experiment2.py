"""Measure how robust routing changes as the uncertainty budget grows."""

from pathlib import Path

import numpy as np
import pandas as pd

from models import solve_robust


# Compare each robust flow to the same nominal reference flow.
def run_experiment2(instance, nominal, gamma_max=20, step=0.1, tol=1e-6):

    nodes = instance["nodes"]
    edges = instance["edges"]
    b = instance["b"]
    c = instance["c"]
    d = instance["d"]
    u = instance["u"]

    x_nominal = np.array([nominal["flow"][e] for e in edges])

    active_nominal = x_nominal > tol

    denominator = np.sum(np.abs(x_nominal))

    records = []
    flow_records = {}

    gamma_max = min(gamma_max, instance["m"])

    gamma_grid = np.unique(np.append(np.arange(0, gamma_max, step), gamma_max))

    for gamma in gamma_grid:

        gamma = float(round(gamma, 8))

        robust = solve_robust(nodes, edges, b, c, d, u, gamma)

        x_robust = np.array([robust["flow"][e] for e in edges])

        active_robust = x_robust > tol

        new_arcs = active_robust & ~active_nominal

        removed_arcs = active_nominal & ~active_robust

        flow_distance = np.sum(np.abs(x_robust - x_nominal)) / denominator

        records.append(
            {
                "gamma": gamma,
                "robust_objective": robust["objective"],
                "p": robust["p"],
                "active_arcs": int(active_robust.sum()),
                "new_arcs": int(new_arcs.sum()),
                "removed_arcs": int(removed_arcs.sum()),
                "flow_distance": flow_distance,
                "quantitative_change": bool(np.any(np.abs(x_robust - x_nominal) > tol)),
                "qualitative_change": bool(np.any(active_robust != active_nominal)),
            }
        )

        flow_records[gamma] = robust["flow"]

    results = pd.DataFrame(records)

    Path("results").mkdir(exist_ok=True)

    results.to_csv("results/experiment2.csv", index=False)

    return results, flow_records


# Report the first budget with a flow change or a route change.
def identify_transitions(results):

    quantitative = results[results["quantitative_change"]]

    qualitative = results[results["qualitative_change"]]

    first_quantitative = quantitative.iloc[0] if not quantitative.empty else None

    first_qualitative = qualitative.iloc[0] if not qualitative.empty else None

    print("\nFirst quantitative transition:")
    print(first_quantitative)

    print("\nFirst qualitative transition:")
    print(first_qualitative)

    return (first_quantitative, first_qualitative)


# Describe arc-level changes for a selected robust solution.
def inspect_changed_arcs(instance, nominal_flow, robust_flow, tol=1e-6):

    records = []

    for e in instance["edges"]:

        xn = nominal_flow[e]
        xr = robust_flow[e]

        if abs(xr - xn) <= tol:
            continue

        if xn <= tol and xr > tol:
            status = "New"

        elif xn > tol and xr <= tol:
            status = "Removed"

        else:
            status = "Redistributed"

        records.append(
            {
                "arc": e,
                "nominal_flow": xn,
                "robust_flow": xr,
                "flow_change": xr - xn,
                "nominal_unit_cost": instance["c"][e],
                "deviation_bound": instance["d"][e],
                "capacity": instance["u"][e],
                "nominal_exposure": instance["d"][e] * xn,
                "robust_exposure": instance["d"][e] * xr,
                "status": status,
            }
        )

    df = pd.DataFrame(records)

    if not df.empty:
        df = df.sort_values("flow_change", key=lambda x: x.abs(), ascending=False)

    return df
