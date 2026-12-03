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

## Run

Use Python 3.12 and a working Gurobi installation and license. From the project root:

```sh
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
venv/bin/python small_example.py
venv/bin/python experiment1.py
```

Open `run.ipynb` with the `venv` kernel to run all three experiments and regenerate the figures. Scripts use paths relative to the project root and write CSV files to `results/` and PDFs to `figures/`.
