"""The experiment of the feasibility study of the live layer.

For each fault of ``faults.json`` the script builds a copy of the package with the fault,
lets ``live/live_consumer.py`` run the workload of the unit against it, and reads the
spans with ``babregen_slm.live`` under three conditions:

    A  no message of an exception and no value reaches the model
    B  the message of the first exception of a signal reaches the model
    C  the message, the argument and the result reach the model

The local model is asked once for each signal. The script writes one JSON line for each
signal to ``results.jsonl``: what the pipeline said and what the ground truth is. It
writes no record. Run it in the environment of babregen-slm, from this directory's parent:

    uv run --project ../../babregen-slm python live/run_experiment.py --model NAME

The ground truth of a signal: it holds a violation when the outcome of one of its calls
differs from the outcome of the module without the fault. The intent items that count as
right are those of the fault.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from babregen.spec import load_spec
from babregen_slm.live import choose_intent, read_spans, signals_of
from babregen_slm.lmstudio import LmStudioClient

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
CONDITIONS = {
    "A": {"messages": False, "values": False},
    "B": {"messages": True, "values": False},
    "C": {"messages": True, "values": True},
}
OTEL = [
    "--with",
    "opentelemetry-sdk",
    "--with",
    "opentelemetry-exporter-otlp-json-file",
]


def outcome(function, arg) -> str:
    try:
        return repr(function(arg))
    except Exception as exc:  # noqa: BLE001 - the type of any exception is the outcome
        return type(exc).__name__


def variant_source(fault: dict) -> str:
    text = (PROJECT / f"src/mathregen/{fault['module']}.py").read_text(encoding="utf-8")
    for old, new in fault["edits"]:
        assert text.count(old) == 1, (fault["id"], old)
        text = text.replace(old, new)
    return text


def outcomes(source: str, name: str, args: list) -> list[str]:
    scope: dict = {}
    exec(compile(source, name, "exec"), scope)  # noqa: S102 - the module of this project
    return [outcome(scope[name], arg) for arg in args]


def record_spans(fault: dict, args: list, values: bool, work: Path) -> Path:
    """The spans of the consumer for one fault: a copy of the package with the fault
    comes first on the path of the consumer."""
    source = work / "src"
    shutil.rmtree(source, ignore_errors=True)
    shutil.copytree(PROJECT / "src", source)
    (source / f"mathregen/{fault['module']}.py").write_text(
        variant_source(fault), encoding="utf-8"
    )
    workload = work / "workload.jsonl"
    workload.write_text(
        "".join(json.dumps({"fn": fault["fn"], "arg": arg}) + "\n" for arg in args),
        encoding="utf-8",
    )
    out = work / f"{fault['id']}-{'values' if values else 'plain'}.jsonl"
    command = ["uv", "run", "-q", "--project", str(PROJECT), *OTEL, "python"]
    command += [str(PROJECT / "live/live_consumer.py"), str(workload), "-o", str(out)]
    if values:
        command.append("--values")
    env = dict(os.environ, PYTHONPATH=str(source))
    env.pop("VIRTUAL_ENV", None)
    subprocess.run(command, check=True, env=env, cwd=PROJECT, capture_output=True)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the experiment of the live layer."
    )
    parser.add_argument("--model", required=True)
    parser.add_argument("--endpoint", default="http://127.0.0.1:1234")
    parser.add_argument("--only", nargs="*", help="the ids of the faults to run")
    parser.add_argument("--conditions", default="ABC")
    parser.add_argument("--reverse", action="store_true", help="the workload backwards")
    parser.add_argument("-o", "--output", default=str(HERE / "results.jsonl"))
    args = parser.parse_args(argv)

    plan = json.loads((HERE / "faults.json").read_text(encoding="utf-8"))
    spec = load_spec(PROJECT)
    units = {name: unit.public for name, unit in spec.units.items()}
    client = LmStudioClient(args.endpoint)
    traces = HERE / "traces"
    traces.mkdir(exist_ok=True)
    with (
        tempfile.TemporaryDirectory() as tmp,
        open(args.output, "a", encoding="utf-8") as log,
    ):
        for fault in plan["faults"]:
            if args.only and fault["id"] not in args.only:
                continue
            calls = plan["workloads"][fault["fn"]]
            if args.reverse:
                calls = calls[::-1]
            reference = outcomes(
                (PROJECT / f"src/mathregen/{fault['module']}.py").read_text("utf-8"),
                fault["fn"],
                calls,
            )
            actual = outcomes(variant_source(fault), fault["fn"], calls)
            differs = [a != b for a, b in zip(actual, reference, strict=True)]
            for condition in args.conditions:
                flags = CONDITIONS[condition]
                file = record_spans(fault, calls, flags["values"], Path(tmp))
                shutil.copy(file, traces / file.name)
                spans = read_spans(file)
                assert len(spans) == len(calls), (fault["id"], len(spans))
                index = {span.span_id: number for number, span in enumerate(spans)}
                got = signals_of(spans, units, **flags)
                assert got.foreign == 0
                for signal in got.found:
                    members = [index[ident] for ident in signal.span_ids]
                    unit = spec.units[signal.unit]
                    items = [(item.id, item.invariant) for item in unit.intent]
                    began = time.monotonic()
                    choice = choose_intent(client, args.model, signal, items)
                    seconds = round(time.monotonic() - began, 1)
                    row = {
                        "fault": fault["id"],
                        "condition": condition,
                        "reverse": args.reverse,
                        "model": args.model,
                        "unit": signal.unit,
                        "unit_right": signal.unit == f"mathregen.{fault['module']}",
                        "outcome": signal.exception_type or "returned",
                        "calls": [calls[i] for i in members],
                        "violation": any(differs[i] for i in members),
                        "mixed": len({differs[i] for i in members}) > 1,
                        "truth": fault["intent"],
                        "intent": choice.intent,
                        "verdict": choice.verdict,
                        "seconds": seconds,
                    }
                    log.write(json.dumps(row) + "\n")
                    log.flush()
                    print(
                        f"{fault['id']:12} {condition} {row['outcome']:18} "
                        f"violation={row['violation']!s:5} -> {choice.intent or 'none':6} "
                        f"{choice.verdict:9} {seconds:5.1f}s",
                        flush=True,
                    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
