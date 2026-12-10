# IE 430 - Group <nn>

Term project of IE 430 Logistics Systems Planning and Design (Sabancı University): vehicle routing
heuristics of your own, compared with the heuristic solver of the SML Lab VRP Solver.

> **Before you start.** This repository was created from the course template. Name it
> `ie430-group-<nn>` (your group number), keep it **private**, add all group members, and add the
> teaching assistant's GitHub account, `furkankyildirim`, as a collaborator. Then fill in the
> parts in angle brackets below and delete this note. The rules, the tool, the evidence protocol and
> the deadlines are in the Student Documentation; section numbers below refer to it.

## Group

| Member | GitHub account |
|---|---|
| <name> | <account> |
| <name> | <account> |

Who did what in each phase: see [CONTRIBUTIONS.md](CONTRIBUTIONS.md).

## Setup

Python 3.10 or newer. From a clean virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## How to run everything

One command re-creates each table and figure of a report (Section 7.4). Fill in one row per reported
table or figure, and name the seed and the time limit if the command needs them.

| Table or figure in the report | Command |
|---|---|
| <for example: Phase 1, time-limit study> | `<command>` |

## Results at a glance

| Phase | Map | Method | Time limit | Cost | Gap to best known | Routes | Checker OK |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## Repository layout

| Folder or file | Content |
|---|---|
| `instance/` | the instance files provided by the instructor; do not edit them |
| `matrices/` | your distance and duration matrices, with the date you built them (Section 7.1) |
| `phase1/`, `phase2/`, `phase3/` | code and results of each phase, as described in the phase documentation |
| `competition/` | solution file and run log of each in-class competition |
| `tools/` | `build_matrices.py`, `checker.py`, `visualize.py`, `parse_tool_response.py` |
| `figures/` | all figures (PNG for the reports, interactive HTML for maps) |
| `evidence/` | everything taken from the SML Lab VRP Solver, and `runs.csv` (Section 6) |
| `report/` | the phase reports and the final report as PDF |

## Before each deadline (Section 10)

- [ ] Everything is pushed, and `git tag phase<k>` is pushed (`git push origin phase<k>`).
- [ ] The report PDF, with the contribution statement, is in `report/`.
- [ ] Every tool run has its evidence files and a row in `evidence/runs.csv`.
- [ ] `tools/checker.py` confirms every solution you report, and your matrices match the tool's costs.
- [ ] Every member has commits in this phase and has run at least 1/n of the tool runs (`executedBy`).
- [ ] The repository is shared with `furkankyildirim` and with all group members.
