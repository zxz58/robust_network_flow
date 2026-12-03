"""Nominal and budgeted-uncertainty network flow models."""

import numpy as np
import gurobipy as gp
from gurobipy import GRB


# Minimize nominal arc costs under capacity and flow-balance constraints.
def solve_nominal(nodes, edges, b, c, u):

    model = gp.Model("nominal_mcf")
    model.Params.OutputFlag = 0

    x = model.addVars(edges, lb=0, ub=u, vtype=GRB.CONTINUOUS, name="x")

    model.setObjective(gp.quicksum(c[e] * x[e] for e in edges), GRB.MINIMIZE)

    for v in nodes:

        model.addConstr(
            gp.quicksum(x[e] for e in edges if e[0] == v)
            - gp.quicksum(x[e] for e in edges if e[1] == v)
            == b[v],
            name=f"balance_{v}",
        )

    model.optimize()

    if model.Status != GRB.OPTIMAL:
        raise RuntimeError(f"Nominal model status: {model.Status}")

    return {"flow": {e: x[e].X for e in edges}, "objective": model.ObjVal}


# Use the linear counterpart of the budgeted uncertainty objective.
def solve_robust(nodes, edges, b, c, d, u, gamma):

    if not 0 <= gamma <= len(edges):
        raise ValueError("Invalid uncertainty budget")

    model = gp.Model("robust_mcf")
    model.Params.OutputFlag = 0

    x = model.addVars(edges, lb=0, ub=u, vtype=GRB.CONTINUOUS, name="x")

    p = model.addVar(lb=0, name="p")

    q = model.addVars(edges, lb=0, name="q")

    model.setObjective(
        gp.quicksum(c[e] * x[e] for e in edges)
        + gamma * p
        + gp.quicksum(q[e] for e in edges),
        GRB.MINIMIZE,
    )

    for v in nodes:

        model.addConstr(
            gp.quicksum(x[e] for e in edges if e[0] == v)
            - gp.quicksum(x[e] for e in edges if e[1] == v)
            == b[v],
            name=f"balance_{v}",
        )

    for e in edges:

        model.addConstr(p + q[e] >= d[e] * x[e], name=f"robust_{e[0]}_{e[1]}")

    model.optimize()

    if model.Status != GRB.OPTIMAL:
        raise RuntimeError(f"Robust model status: {model.Status}")

    return {
        "flow": {e: x[e].X for e in edges},
        "objective": model.ObjVal,
        "p": p.X,
        "q": {e: q[e].X for e in edges},
        "nominal_cost": sum(c[e] * x[e].X for e in edges),
        "protection_cost": (gamma * p.X + sum(q[e].X for e in edges)),
    }


# Charge the largest exposure values, including a fractional final arc.
def worst_case_cost(flow, c, d, gamma):

    if not 0 <= gamma <= len(flow):
        raise ValueError("Invalid uncertainty budget")

    nominal_cost = sum(c[e] * flow[e] for e in flow)

    exposures = sorted([d[e] * flow[e] for e in flow], reverse=True)

    k = int(np.floor(gamma))
    fraction = gamma - k

    protection = sum(exposures[:k])

    if k < len(exposures):
        protection += fraction * exposures[k]

    return nominal_cost + protection
