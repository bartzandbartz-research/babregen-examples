"""A consumer of mathregen that records each call as a span of OpenTelemetry.

The script stands for a program in production: it reads a workload, one call for each
line, calls the public functions of mathregen and writes the spans as OTLP JSON Lines.
mathregen itself knows nothing about OpenTelemetry. The script carries the SDK:

    uv run --with opentelemetry-sdk --with opentelemetry-exporter-otlp-json-file \
        python live/live_consumer.py WORKLOAD -o traces.jsonl

A line of the workload is a JSON object: ``{"fn": "fibonacci", "arg": 10}``. A span has
the name of the function and the attribute ``code.function.name``. An exception that
leaves the function is recorded by the SDK as the event ``exception``, and the span gets
the status ``Error``. With ``--values`` the argument and the result are recorded as the
attributes ``mathregen.arg`` and ``mathregen.result``; without it no value of the
workload reaches the file except in the message of an exception.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from opentelemetry.exporter.otlp.json.file.trace_exporter import FileSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor

from mathregen import fibonacci, nth_prime

FUNCTIONS = {"fibonacci": fibonacci, "nth_prime": nth_prime}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Record each call of a workload as a span of OpenTelemetry."
    )
    parser.add_argument("workload", help="a JSON Lines file, one call for each line")
    parser.add_argument("-o", "--output", required=True, help="the file of the spans")
    parser.add_argument(
        "--values", action="store_true", help="record the argument and the result"
    )
    args = parser.parse_args(argv)

    out = Path(args.output)
    out.unlink(missing_ok=True)
    provider = TracerProvider(
        resource=Resource.create({"service.name": "mathregen-consumer"})
    )
    provider.add_span_processor(SimpleSpanProcessor(FileSpanExporter(out)))
    tracer = provider.get_tracer("live_consumer")

    calls = failed = 0
    for line in Path(args.workload).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        call = json.loads(line)
        function = FUNCTIONS[call["fn"]]
        name = f"{function.__module__}.{function.__qualname__}"
        calls += 1
        try:
            with tracer.start_as_current_span(
                call["fn"], attributes={"code.function.name": name}
            ) as span:
                if args.values:
                    span.set_attribute("mathregen.arg", repr(call["arg"]))
                result = function(call["arg"])
                if args.values:
                    span.set_attribute("mathregen.result", repr(result)[:200])
        except Exception:  # noqa: BLE001 - the span has recorded it; the consumer goes on
            failed += 1
    provider.shutdown()
    print(f"{calls} calls, {failed} ended with an exception, spans in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
