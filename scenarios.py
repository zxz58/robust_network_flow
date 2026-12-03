"""Sample and validate sparse or diffuse uncertainty scenarios."""

import numpy as np


# Spend the budget on whole arcs, then one fractional arc if needed.
def sample_sparse(m, gamma, n_scenarios, rng):

    if not 0 <= gamma <= m:
        raise ValueError("Invalid uncertainty budget")

    zeta = np.zeros((n_scenarios, m))

    k = int(np.floor(gamma))
    fraction = gamma - k

    for i in range(n_scenarios):

        permutation = rng.permutation(m)

        zeta[i, permutation[:k]] = 1.0

        if k < m and fraction > 0:
            zeta[i, permutation[k]] = fraction

    return zeta


# Scale independent arc deviations to respect the total budget.
def sample_diffuse(m, gamma, n_scenarios, rng):

    if not 0 <= gamma <= m:
        raise ValueError("Invalid uncertainty budget")

    zeta = rng.uniform(0, 1, size=(n_scenarios, m))

    row_sums = zeta.sum(axis=1, keepdims=True)

    scale = np.minimum(1.0, gamma / row_sums)

    return zeta * scale


# Check box constraints and the uncertainty-budget constraint.
def validate_scenarios(zeta, gamma, tol=1e-8):

    assert np.all(zeta >= -tol)

    assert np.all(zeta <= 1 + tol)

    assert np.all(zeta.sum(axis=1) <= gamma + tol)
