# The experiment of the feasibility study of the live layer

The study and its verdict are in ADR 0003 of babregen (`docs/adr/0003-live-layer.md`).
This directory holds what the experiment ran and what it produced.

| file | what it is |
|:--|:--|
| `live_consumer.py` | a consumer of mathregen that records each call as a span of OpenTelemetry |
| `faults.json` | the workloads, the nine faults and their ground truth, fixed before the runs |
| `run_experiment.py` | builds each fault, runs the consumer, reads the spans with `babregen_slm.live` and asks the local model |
| `run_evaluations.py` | the comparison: the durable evaluations against each fault |
| `score.py` | scores `results.jsonl` against the ground truth |
| `results.jsonl` | one line for each signal: 153 of the experiment and 12 of the masking control |
| `traces/` | the spans of the last run of each fault, as the file exporter wrote them |
| `mutation/` | the mutation analysis of the six units of mathregen and spanregen (`babregen mutate --out`), for section 10 of the ADR |
| `compare_regenerated_*.py` | compare the archived regenerated modules with the original on many calls; run from the root of babregen-examples |

The runs need babregen-slm with the module `babregen_slm.live` (babregen-slm 0.14.0 or newer)
and a model server on this machine:

```bash
uv run --project ../../babregen-slm python live/run_experiment.py --model qwen4-35b-a3b
uv run python live/run_evaluations.py
python live/score.py
```

`traces/FIB-A-plain.jsonl` is from the masking control, whose workload runs backwards. Every
other file of `traces/` is from the workload in the order of `faults.json`.
