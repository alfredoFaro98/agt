# Minimal Network Security Sets via Game Theory

**Alfredo Farò — Algorithmic Game Theory, University of Calabria, A.Y. 2026/2027**

This submission implements the three parts of the assignment:

1. A strategic game whose pure Nash equilibria correspond to minimal network security sets.
2. A coalitional approach using characteristic functions and Shapley values.
3. Welfare-maximising allocation to security vendors with unlimited or limited stock.

## Run the project

Use **Python 3.13 or 3.14**. Open a terminal in this folder: it contains
`esperimenti.py`, `requirements.txt` and `src/`.

### Windows — PowerShell

Replace the example path with the location where you extracted the submission.

```powershell
cd "C:\path\to\Alfredo_Faro_AGT_Project"
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe esperimenti.py
```

For Python 3.14, replace `py -3.13` with `py -3.14`. If the `py` launcher is not
available, use `python -m venv .venv` after checking that `python --version`
reports Python 3.13 or 3.14.

### Linux or macOS

```bash
cd /path/to/Alfredo_Faro_AGT_Project
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python esperimenti.py
```

For Python 3.14, replace `python3.13` with `python3.14`.

No activation command is needed. After the first installation, run only the last
command to repeat the experiments.

## Run it on your own network

The functions in `src/` accept any simple, undirected NetworkX graph without
self-loops. Save this example as `my_network.py` next to `esperimenti.py`:

```python
import networkx as nx
from src.coalizionale import V_ARCHI, minimal_set_da_shapley, shapley_formula
from src.grafi import is_minimal
from src.matching import assegna_capacita_limitata, genera_istanza, social_welfare
from src.strategico import best_response_dynamics, fictitious_play, regret_matching

G = nx.karate_club_graph()  # replace with your own graph

# Part 1: strategic game
for algorithm in (best_response_dynamics, fictitious_play, regret_matching):
    result = algorithm(G, seed=0)
    print(result.algoritmo, result.convergenza, sorted(result.insieme))

# Part 2: minimal set from the Shapley values
S = minimal_set_da_shapley(G, shapley_formula(G, V_ARCHI))
print("Shapley", is_minimal(G, S), sorted(S))

# Part 3: 5 vendors, each with 1 to 3 items
instance = genera_istanza(sorted(S), n_vendor=5, seed=0, capacita_max=3)
assignment = assegna_capacita_limitata(instance)
print("Vendors", assignment, social_welfare(instance, assignment))
```

Run it with the same Python, for example
`.\.venv\Scripts\python.exe my_network.py` on Windows or
`.venv/bin/python my_network.py` on Linux and macOS.

To load an edge list with integer node labels (SNAP format, uncompressed), use
`leggi_edgelist("file.txt")` from `src.grafi`: it ignores edge directions and
removes self-loops. Otherwise, directed graphs and multigraphs must be converted
with `nx.Graph(G)` and self-loops removed; the program stops with an explanatory
message if they are not.

## What the program does

`esperimenti.py` is the command-line entry point. It runs the three parts of the
project on the assignment graph and on regular, Erdős–Rényi and Barabási–Albert
graphs, using fixed seeds. It prints summaries in the terminal and saves:

- numerical results and Markdown tables in `results/`;
- plots in `figure/`.

The submission already includes these outputs, so they can be inspected before
running the program. Running the experiments regenerates them. Execution takes
roughly one minute on the development machine; measured runtimes vary by computer.
Plot windows are not opened automatically: open the PNG files in `figure/`.

## Files

| File or directory | Purpose |
|---|---|
| `Report.pdf` | English report: models, proofs, experiments and discussion |
| `Report_IT.pdf` | Italian version of the report |
| `Slides.pdf` | English presentation |
| `esperimenti.py` | Entry point that regenerates the experiments |
| `src/grafi.py` | Graph generation and checks for security sets and minimality |
| `src/strategico.py` | Strategic game, BRD, Fictitious Play and Regret Matching |
| `src/coalizionale.py` | Characteristic functions, Shapley computation and minimal-set construction |
| `src/matching.py` | Vendor instances, utility and optimal assignments |
| `results/`, `figure/` | Precomputed experimental outputs |
| `requirements.txt` | Dependencies needed to run this submission |

The optional interface and the development test suite are kept in the
[project repository](https://github.com/alfredoFaro98/agt), outside this compact
submission. They are not needed to run `esperimenti.py`.

## Troubleshooting

- **A dependency is missing:** install `requirements.txt` using the same `.venv`
  Python used to launch the program.
- **No graph window appears:** this is expected. Plots are saved in `figure/`.
- **The program is still running:** wait for the terminal prompt to return. Some
  Shapley computations enumerate all coalitions and others sample many permutations.
