# evidence/

Everything taken from the SML Lab VRP Solver (Section 6). For every tool run, save the four files and add
one row to `runs.csv`:

```
evidence/phase<k>/<runId>_<solver>_T<timeout>_{input.png | result.png | request.json | response.json}

example: evidence/phase1/W1-GEO-R03_heuristic_T300_result.png
```

`runId` is `W<phase>-<map>-R<nn>`, where `<map>` is `EUC` or `GEO`; the phase documentation says if a
phase needs a different numbering. Do not edit or reformat the raw request and response.
