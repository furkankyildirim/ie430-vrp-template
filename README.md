# IE 430 - Group <nn>

> [!WARNING]
> **A mistake made by an AI agent is your mistake.** You may use AI coding agents, but your group answers
> for every line they write and every number they produce. Review every change before you commit it,
> run `evaluate.py` on every solution you report, and check every result against the evidence. If an
> agent imports a forbidden solver library, the rule is broken (rule 10). If it invents or edits a tool
> result, that is a breach of academic integrity (Section 6). If it gets the problem semantics wrong,
> your results are wrong. "The agent did it" is not an excuse. Every member must be able to explain all
> of the code and every number in your reports (Section 2.1).

Term project of IE 430 Logistics Systems Planning and Design (Sabancı University): vehicle routing
heuristics of your own, compared with the heuristic solver of the SML Lab VRP Solver.

**Use the [SML Lab VRP Solver](https://sml-vrp-solver.sabanciuniv.edu) web software** to compare your
results against, and use it as guidance: its costs show how good your solutions are, and its routes show
what a good solution looks like. It is your benchmark, not a substitute for your own heuristic (rule 3).
Use only the heuristic solver.

## Group

| Member | GitHub account |
|---|---|
| <name> | <account> |
| <name> | <account> |

Who did what in each phase: see [CONTRIBUTIONS.md](CONTRIBUTIONS.md).

## Repository layout

| Folder or file | Content |
|---|---|
| `IE 430 Student Documentation.pdf` | the rules that hold in all phases |
| `phase1/`, `phase2/`, `phase3/` | the documentation and the instance files of each phase, released phase by phase, and your work for that phase |
| `evaluate.py` | the evaluator that the instructor team uses to check and rank every solution |

Do not edit the instance files: changing coordinates, demands, windows or the fleet invalidates all your
results (rule 5).

## Solution format

Every solution you report or submit in a competition is a JSON file with one route per used vehicle.
The customers are listed in visiting order; the vehicle's depot is the first and the last stop and is not
listed. IDs are strings, exactly as in the instance file.

```json
{
  "routes": [
    { "vehicle": "V1", "customers": ["12", "5", "33"] },
    { "vehicle": "V2", "customers": ["7", "1", "48", "20"] }
  ]
}
```

Each vehicle has at most one route, and each customer is on exactly one route. Other keys (seed, time
limit, method) may be added; the evaluator ignores them.

## Evaluator

```bash
python evaluate.py phase1/euclidean_instance.txt solution.json
python evaluate.py phase1/geographic_instance.txt solution.json --distances <dist.csv> --durations <time.csv>
```

Matrix CSV: header `id,<id 1>,<id 2>,...`, then one row `<from id>,<values...>` per depot and customer.
