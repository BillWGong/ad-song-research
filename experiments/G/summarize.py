"""Summarize the available complete JSONL records, including partial runs."""
import collections
import json
import pathlib

out = pathlib.Path("results/expG")
summary = {}
for path in sorted(out.glob("lakh*.jsonl")):
    with path.open() as handle:
        rows = [json.loads(line) for line in handle if line.endswith("\n")]
    valid = [row for row in rows if "scores" in row]
    summary[path.name] = {
        "records": len(rows),
        "scored": len(valid),
        "errors": dict(collections.Counter(row["error"] for row in rows if "error" in row)),
        "top": [
            sorted(valid, key=lambda row: (-row["scores"][index], row["name"]))[:10]
            for index in (0, 1)
        ],
    }
(out / "lakh_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
for name, report in summary.items():
    print(name, report["records"], report["scored"], report["errors"])
    for ranking in report["top"]:
        print([(row["name"], row["scores"]) for row in ranking[:3]])
