"""Check the week files in plan/ against schema/plan-week.schema.json.

Run with:  uv run python -m training_data.plan [plan/2026-11-30.json ...]
           With no arguments it checks every file in plan/.

Claude writes one file per week at a review. The app (training-hub) reads
them for Today and Week, so a file that fails here would break those screens.
"""

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

from jsonschema import Draft202012Validator

from training_data.config import PLAN, SCHEMA


def validator() -> Draft202012Validator:
    """The schema, with "format": "date" enforced (jsonschema skips formats by default)."""
    schema = json.loads((SCHEMA / "plan-week.schema.json").read_text())
    return Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)


def problems(path: Path, doc: dict, check: Draft202012Validator) -> list[str]:
    """Everything wrong with one week file. An empty list means it is good."""
    found = [
        f"{'/'.join(str(p) for p in e.absolute_path) or '(top)'}: {e.message}"
        for e in check.iter_errors(doc)
    ]
    if found:
        return found                      # the checks below assume the shape is right

    # What a schema cannot say: the week starts on a Monday, the file is named
    # after it, and every session falls inside it.
    monday = date.fromisoformat(doc["week_of"])
    if monday.weekday() != 0:
        found.append(f"week_of {monday} is a {monday:%A}, not a Monday")
    if path.stem != doc["week_of"]:
        found.append(f"the file should be named {doc['week_of']}.json")
    for i, session in enumerate(doc["sessions"]):
        day = date.fromisoformat(session["date"])
        if not monday <= day <= monday + timedelta(days=6):
            found.append(f"sessions/{i}: {day} is outside the week")
    return found


def summary(doc: dict) -> str:
    """'W4 (Recover and test): 11 sessions, 2 key, 7.9 h planned'. Optional ones are not counted."""
    sessions = [s for s in doc["sessions"] if s["discipline"] != "rest"]
    keys = sum(1 for s in sessions if s.get("key"))
    hours = sum(s.get("minutes", 0) for s in sessions if not s.get("optional")) / 60
    return f"{doc['label']} ({doc['phase']}): {len(sessions)} sessions, {keys} key, {hours:.1f} h planned"


def main() -> None:
    parser = argparse.ArgumentParser(description="Check week files against the schema.")
    parser.add_argument("files", nargs="*", type=Path, help="default: every file in plan/")
    paths = parser.parse_args().files or sorted(PLAN.glob("*.json"))

    check = validator()
    failed = 0
    for path in paths:
        doc = json.loads(path.read_text())
        found = problems(path, doc, check)
        if found:
            failed += 1
            print(f"✗ {path.name}")
            for problem in found:
                print(f"    {problem}")
        else:
            print(f"✓ {path.name}  {summary(doc)}")

    if failed:
        sys.exit(1)                       # a non-zero exit tells Claude the file needs fixing


if __name__ == "__main__":
    main()

