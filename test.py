"""Print basic diagnostics for generated benchmark instances."""

from instances import generate_instance, get_gamma_values

for n in [20, 50, 100]:

    instance = generate_instance(n, seed=42)

    print(
        {
            "n": instance["n"],
            "m": instance["m"],
            "max_flow": instance["max_flow"],
            "attempts": instance["attempts"],
            "gamma": get_gamma_values(instance["m"]),
        }
    )
