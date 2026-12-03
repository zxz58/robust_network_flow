"""Generate feasible directed networks and uncertainty budgets."""

import numpy as np
import networkx as nx


# Retry sampled networks until their source-to-sink capacity meets demand.
def generate_instance(n, density=0.3, demand=100, seed=42, max_attempts=1000):
    rng = np.random.default_rng(seed)

    nodes = list(range(n))
    source = 0
    sink = n - 1

    all_edges = [(i, j) for i in nodes for j in nodes if i != j]

    m = round(density * n * (n - 1))

    for attempt in range(max_attempts):

        # Generate exactly m directed arcs
        indices = rng.choice(len(all_edges), size=m, replace=False)

        edges = sorted(all_edges[i] for i in indices)

        # Generate heterogeneous capacities
        u = dict(zip(edges, rng.integers(10, 31, size=m)))

        # Check feasibility
        graph = nx.DiGraph()
        graph.add_nodes_from(nodes)

        graph.add_weighted_edges_from(
            [(i, j, int(u[i, j])) for i, j in edges], weight="capacity"
        )

        max_flow = nx.maximum_flow_value(graph, source, sink, capacity="capacity")

        if max_flow < demand:
            continue

        # Generate nominal costs and deviations
        c = dict(zip(edges, rng.uniform(1, 10, size=m)))

        d = dict(zip(edges, rng.uniform(0, 5, size=m)))

        b = {v: 0 for v in nodes}
        b[source] = demand
        b[sink] = -demand

        return {
            "n": n,
            "m": m,
            "nodes": nodes,
            "edges": edges,
            "b": b,
            "c": c,
            "d": d,
            "u": u,
            "source": source,
            "sink": sink,
            "max_flow": max_flow,
            "attempts": attempt + 1,
            "seed": seed,
        }

    raise RuntimeError(
        f"Failed to generate feasible instance " f"after {max_attempts} attempts."
    )


# Include small absolute budgets and fractions of the arc count.
def get_gamma_values(m):

    return sorted(set([0, 1, 2, 5, 10, m / 4, m / 2, m]))
