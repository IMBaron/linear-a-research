"""Atomically update CHECKPOINT.json and refresh STATUS.md."""
from __future__ import annotations

import argparse
import datetime
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CKPT_PATH = ROOT / "CHECKPOINT.json"
STATUS_PATH = ROOT / "STATUS.md"


def load_checkpoint() -> dict:
    if CKPT_PATH.is_file():
        return json.loads(CKPT_PATH.read_text(encoding="utf-8"))
    return {
        "phase": "phase_0_init",
        "completed_steps": [],
        "sealed_splits": {},
        "key_metrics": {},
        "artifacts": [],
        "next_command": "python scripts/pin_data.py",
        "notes": [],
        "updated_utc": "",
    }


def save_checkpoint(data: dict) -> None:
    data["updated_utc"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tmp = CKPT_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(CKPT_PATH)
    render_status(data)


def render_status(data: dict) -> None:
    lines = [
        "# Linear A Research — Live Status Dashboard",
        "",
        f"- **Updated (UTC):** `{data.get('updated_utc', '')}`",
        f"- **Current Phase:** `{data.get('phase', '')}`",
        f"- **Next Command to Resume:** `{data.get('next_command', '')}`",
        "",
        "## Completed Steps",
    ]
    steps = data.get("completed_steps", [])
    if not steps:
        lines.append("- *(none yet)*")
    else:
        for s in steps:
            lines.append(f"- [x] **{s['id']}** ({s.get('utc', '')}): {s['summary']}")

    lines.extend(["", "## Sealed Splits"])
    splits = data.get("sealed_splits", {})
    if not splits:
        lines.append("- *(not yet created)*")
    else:
        for k, v in splits.items():
            lines.append(f"- `{k}`: `{json.dumps(v, ensure_ascii=False)}`")

    lines.extend(["", "## Key Metrics"])
    metrics = data.get("key_metrics", {})
    if not metrics:
        lines.append("- *(none yet)*")
    else:
        for k, v in metrics.items():
            lines.append(f"- **{k}:** `{json.dumps(v, ensure_ascii=False)}`")

    lines.extend(["", "## Generated Artifacts"])
    arts = data.get("artifacts", [])
    if not arts:
        lines.append("- *(none yet)*")
    else:
        for a in arts:
            lines.append(f"- `{a}`")

    notes = data.get("notes", [])
    if notes:
        lines.extend(["", "## Notes / Open Decisions"])
        for n in notes:
            lines.append(f"- {n}")

    tmp = STATUS_PATH.with_suffix(".md.tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    tmp.replace(STATUS_PATH)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True)
    ap.add_argument("--step-id", required=True)
    ap.add_argument("--summary", required=True)
    ap.add_argument("--next-command", required=True)
    ap.add_argument("--metric", action="append", default=[], help="key=json_value")
    ap.add_argument("--split", action="append", default=[], help="key=json_value")
    ap.add_argument("--artifact", action="append", default=[])
    ap.add_argument("--note", action="append", default=[])
    args = ap.parse_args()

    ckpt = load_checkpoint()
    ckpt["phase"] = args.phase
    ckpt["next_command"] = args.next_command
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    existing_ids = {s["id"] for s in ckpt["completed_steps"]}
    if args.step_id not in existing_ids:
        ckpt["completed_steps"].append({"id": args.step_id, "summary": args.summary, "utc": now})
    else:
        for s in ckpt["completed_steps"]:
            if s["id"] == args.step_id:
                s["summary"] = args.summary
                s["utc"] = now
    for item in args.metric:
        k, v = item.split("=", 1)
        try:
            ckpt["key_metrics"][k] = json.loads(v)
        except json.JSONDecodeError:
            ckpt["key_metrics"][k] = v
    for item in args.split:
        k, v = item.split("=", 1)
        try:
            ckpt["sealed_splits"][k] = json.loads(v)
        except json.JSONDecodeError:
            ckpt["sealed_splits"][k] = v
    for a in args.artifact:
        if a not in ckpt["artifacts"]:
            ckpt["artifacts"].append(a)
    for n in args.note:
        if n not in ckpt["notes"]:
            ckpt["notes"].append(n)
    save_checkpoint(ckpt)
    print(f"CHECKPOINT_UPDATED phase={args.phase} step={args.step_id}")


if __name__ == "__main__":
    main()
