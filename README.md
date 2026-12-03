# Robust network flow experiments

Python experiments for minimum-cost flow with a budgeted uncertainty set on arc costs. The code compares nominal and robust solutions, routing transitions, and performance under sampled scenarios.

## Layout

| Path | Purpose |
| --- | --- |
| `models.py` | Nominal and robust optimization models; worst-case cost calculation |
| `instances.py` | Feasible random network generation and budget values |
| `scenarios.py` | Sparse and diffuse uncertainty samples |
| `experiment1.py` | Cost comparison across network sizes and budgets |
| `experiment2.py` | Flow and route changes over a fine budget grid |
| `experiment3.py` | Paired evaluations under sampled scenarios |
| `visualization.py` | Figures for experiments 1 and 3 |
| `run.ipynb` | End-to-end analysis, including the experiment 2 figure |
| `small_example.py`, `test.py` | Small demonstration and instance diagnostics |
| `results/`, `figures/` | Saved experiment outputs |
| `results_1130/`, `upload/`, `*.zip` | Historical and packaged outputs |

## Reproduce every figure

Use Python 3.12 and a working Gurobi license. Run the notebook from the **project root**: the code reads and writes paths relative to the current directory. The random seeds and experiment settings below are already set in `run.ipynb`.

1. Create the environment and install the pinned dependencies from the project root:

   ```sh
   python3.12 -m venv venv
   venv/bin/python -m pip install -r requirements.txt
   ```

2. Open `run.ipynb` in a Jupyter-compatible editor, select this project's `venv` Python kernel, and run **all cells from top to bottom**. If you need a notebook interface, install one in the environment with `venv/bin/python -m pip install jupyterlab`, then start it from the project root with `venv/bin/python -m jupyter lab`.

3. Check the generated files in `figures/`:

   | Figure | Notebook step | Inputs and settings |
   | --- | --- | --- |
   | `figure1_robustness_curve.pdf` | Experiment 1 calls `run_experiment1()`, validates its results, then calls `plot_experiment1(results)`. | Network sizes 20, 50, 100; instance seed 42; uncertainty budgets from `get_gamma_values(m)`. Writes `results/experiment1.csv`. |
   | `figure2_routing_transition.pdf` | Experiment 2 runs both budget grids, then plots the saved coarse and fine CSVs. | The 50-node instance and nominal solution from experiment 1. Coarse grid: `gamma_max=20`, `step=0.1`; fine grid: `gamma_max=0.6`, `step=0.001`. The notebook saves `results/experiment2.csv` and `results/experiment2_fine.csv` separately before plotting. |
   | `experiment3_sparse.pdf` | Experiment 3 calls `run_experiment3(instances, solutions, n_scenarios=200, seed=2026)`, then `plot_experiment3(results3, method="sparse")`. | Uses the instances and solutions from experiment 1. Writes `results/experiment3.csv` and `results/experiment3_scenarios.csv`. |
   | `experiment3_diffuse.pdf` | The same experiment 3 cell calls `plot_experiment3(results3, method="diffuse")`. | Uses the diffuse scenarios from the same seeded run. |

The notebook's experiment 2 plotting cell reads both CSVs, so run the two experiment 2 calculation cells before it. Re-running all cells will overwrite the corresponding CSV and PDF files. The `small_example.py` and `test.py` scripts are optional diagnostics; they are not needed to produce the figures.
