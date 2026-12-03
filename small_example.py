"""Solve a small hand-built network to demonstrate both models."""

from models import solve_nominal, solve_robust, worst_case_cost

nodes = ["s", "a", "b", "c", "t"]

edges = [
    ("s", "a"),
    ("a", "t"),
    ("s", "b"),
    ("b", "t"),
    ("s", "c"),
    ("c", "t"),
    ("a", "b"),
    ("b", "c"),
]

b = {"s": 14, "a": 0, "b": 0, "c": 0, "t": -14}

c = dict(zip(edges, [1, 1, 2, 2, 2.5, 2.5, 2, 2]))

d = dict(zip(edges, [4, 4, 2, 2, 1, 1, 1, 1]))

u = dict(zip(edges, [14, 14, 14, 14, 14, 14, 6, 6]))

gamma = 2

nominal = solve_nominal(nodes, edges, b, c, u)

robust = solve_robust(nodes, edges, b, c, d, u, gamma)

print("Nominal solution:")
print(nominal)

print("\nRobust solution:")
print(robust)

print("\nWorst-case nominal cost:")
print(worst_case_cost(nominal["flow"], c, d, gamma))

print("\nWorst-case robust cost:")
print(worst_case_cost(robust["flow"], c, d, gamma))

print("\nFlow comparison:")

for e in edges:
    print(e, round(nominal["flow"][e], 4), round(robust["flow"][e], 4))

assert abs(robust["objective"] - worst_case_cost(robust["flow"], c, d, gamma)) < 1e-6

print("\nValidation passed.")
