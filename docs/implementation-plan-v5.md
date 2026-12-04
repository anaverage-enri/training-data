# `training-data` + `training-hub` — Implementation Plan v5

The first phase of the app from the brief of 28 November: a PWA on your phone. It shows:
- today's readiness and guardrails
- the week planned against what you did
- each session's charts and laps
- your trends
- the race
- the coach's log

It reads this repo's files straight from GitHub Pages, so a sync reaches the phone without
a deploy.

**Written to be implemented by hand, in order.** It comes in two parts:
- **Part A** makes small changes to this repo.
- **Part B** builds the app in a new repo, `training-hub`.

Every file is given complete. Read the "why", type or paste it, run the check, then move on.

**What was run.** On 2026-11-28, against a copy of this repo (256 sessions, 188 days):
- **Python:** every listing in Part A, with `uv run`.
- **The app:** rebuilt one step at a time from a fresh `create-vite` scaffold, exactly as
  Part B builds it. `vue-tsc` and `vite build` passed at every step, and the finished copy
  matched the prototype file for file.
- **The 12 tests,** which read your real files. They reproduce the 24 Nov review (7-day HRV
  under the floor 4 days running, readiness under 30 on 4 of 5 mornings) and W4's planned
  against done.
- **Every screen,** in Chrome, in light and dark mode, 500 px wide (Chrome's narrowest window).

**Not run for real**, and marked where they come up:
- anything on GitHub: creating `training-hub`, turning Pages on, the Actions deploy
- the install on your iPhone
- the service worker offline
- `bin/sync.sh` committing `plan/`, which is a one-word change

v4 is fully built; Step A0 moves it to `docs/archive/`. The design and its reasons are in the
brief: `~/.claude/plans/i-want-to-turn-snoopy-book-of-d25f459c-f84a-4fca-9818-0202c15a867f.md`.

---

## Part 1 — What you're building

```
Garmin Connect
   │  Mac, launchd, 22:30 (garminconnect): unchanged
   ▼
training-data ── raw/ → tables/                  the Python pipeline, plus one column: fit
   │             CLAUDE · ATHLETE · PLAN · LOG    you and Claude, at reviews
   │             plan/2026-11-23.json             new: the week as data, named by its Monday
   │  git push → GitHub Pages, on its own
   ▼
anaverage-enri.github.io/training-data/…   CSV · JSON · Markdown · FIT
   ▲  same-origin fetch, when the app opens
anaverage-enri.github.io/training-hub/     the PWA: cached for offline, on the Home Screen
```

| Repo | Holds | Written by | Served at |
|---|---|---|---|
| `training-data` | The pipeline, `raw/`, `tables/`, the coach's files, the week files | `bin/sync.sh`, and Claude with you at reviews | `https://anaverage-enri.github.io/training-data/`, straight from `main` |
| `training-hub` | The app: Vue 3 and TypeScript | You | `https://anaverage-enri.github.io/training-hub/`, deployed by Actions when its code changes |

Both sites share one origin, `https://anaverage-enri.github.io`. The app fetches
`/training-data/tables/daily-2026.csv` as if it were one of its own files: no CORS, no token,
and no rebuild when the data changes.

### The six screens

| Screen | Shows |
|---|---|
| Today | Readiness on waking; last night's sleep, HRV and resting HR against your baseline; any guardrail that has fired; today's and tomorrow's sessions, and why |
| Week | Planned against done for each day, hours per sport against the plan, % of run time in Z0–2 |
| Session | The table row as tiles, time in HR zones, HR, pace or speed and power over time, laps, and the planned session it matched |
| Trends | 7-day HRV in its band, readiness, sleep, resting HR, hours per week by sport, VO2max, half-marathon prediction, and the aerobic trend at HR 150–155 |
| Race | Days to Da Nang, and the Targets and Season sections of `PLAN.md` |
| Coach | `LOG.md` as entries, `PLAN.md`, `ATHLETE.md` |

### What changes in this repo

| | |
|---|---|
| Add | `schema/plan-week.schema.json`, `src/training_data/plan.py`, `plan/2026-11-23.json`, `.nojekyll`; the `jsonschema` dependency; Pages turned on |
| Change | `config.py` gains two paths, `tables.py` one column, and `sync.sh` commits `plan/` too. `CLAUDE.md` explains week files; `README.md` gets the layout and a **Published** section |
| Keep | Everything else: fetch, the refresh window, the retries, launchd |

---

## Part 2 — Design decisions

1. **Two repos.**
   - Each needs its own `CLAUDE.md`: this one makes Claude your coach, the app needs a
     developer's brief.
   - `sync.sh` commits only on `main`, so weeks of app branches here would hold back the data.
   - Daily data pushes would bury the app's history.
2. **The app reads the data when it opens, not when it's built.**
   - Pages serves this repo as it is on `main`. Both sites share an origin, so the fetches are
     plain.
   - In development, `vite.config.ts` serves `../training-data` at the same path. The code
     never knows the difference, and a week file Claude has just written shows up before it's
     synced.
3. **No export step.**
   - The app parses the CSVs (`d3-dsv`) and decodes FIT files with Garmin's JavaScript SDK,
     the same SDK `fit.py` uses in Python. It computes everything else in TypeScript.
   - The one change to the tables is a `fit` column, so the app can find each session's file.
4. **Week files are checked twice.**
   - Strictly, by `training_data.plan`, before the sync commits them: the JSON Schema, a Monday
     start, the right name, the dates inside the week.
   - Leniently, by `zod` in the app.
   - The file is named by its Monday. The plan's own label goes inside, because `PLAN.md` and
     `LOG.md` count W1–W27, not ISO weeks.
5. **Computed numbers say so.**
   - The guardrails, planned against done and the zone shares are the app's arithmetic on
     Garmin's columns, and the screens label them. `tables/` stays Garmin's alone.
   - The thresholds come from the week file, so the coach can tune them. `PLAN.md`'s values are
     the fallback.
6. **Charts.**
   - Observable Plot, with the colours of the dataviz reference palette.
   - The palette passed the colour-blind validator in light and dark. The HR-zone ramp failed
     at six steps, so Z0 is grey and Z1–Z5 are five steps of one blue.
   - One measure per chart, never two y-axes.
   - Every chart has a crosshair tooltip and a table view.
7. **Offline.** A service worker caches the data network-first with a 4-second timeout, and
   FIT files cache-first, because a synced FIT never changes. The icons are generated from one
   SVG at build time.
8. **A light first screen.**
   - Hash URLs (`#/week`), because Pages can't send every path to `index.html`.
   - Every screen but Today loads on its first visit, so Plot and the FIT SDK (about 700 kB)
     stay off Today.

---

## Part 3 — Part A: `training-data`

Prerequisites: on `main` with a clean tree. Steps A0–A7 are one branch and one PR. A8 is a
setting on GitHub, after the merge.

**The v4 rule still holds: never `git add -A`.** `raw/` and `tables/` belong to `bin/sync.sh`.
Stage by path.

### Step A0 — Branch, and archive v4

```bash
git switch -c feat/week-files
git mv docs/implementation-plan-v4.md docs/archive/
```

### Step A1 — `schema/plan-week.schema.json`

This is the contract between Claude, who writes a week file at each review, and the app, which
reads it. A session needs a date, a slot, a discipline, a title and a reason, and nothing else
is required.

`guardrails` carries the thresholds from **Guardrails** in `PLAN.md`, so a week can tighten one
without a code change. `additionalProperties: false` turns a typo into an error instead of a
field nobody reads.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "plan-week.schema.json",
  "title": "Training week",
  "description": "One week of the plan, written by Claude at a review. File: plan/<week_of>.json.",
  "type": "object",
  "additionalProperties": false,
  "required": ["week_of", "label", "phase", "sessions"],
  "properties": {
    "$schema": { "type": "string" },
    "week_of": {
      "type": "string",
      "format": "date",
      "description": "The Monday the week starts on, YYYY-MM-DD. Also the file name."
    },
    "label": {
      "type": "string",
      "description": "The plan's own name for the week, as PLAN.md and LOG.md use it: W5."
    },
    "phase": { "type": "string", "description": "Base 1, Build, Taper..." },
    "focus": { "type": "string", "description": "One or two sentences: what the week is for." },
    "hours": {
      "type": "object",
      "additionalProperties": false,
      "required": ["low", "high"],
      "properties": {
        "low": { "type": "number", "minimum": 0 },
        "high": { "type": "number", "minimum": 0 }
      },
      "description": "Target hours for the week, a range."
    },
    "guardrails": { "$ref": "#/$defs/guardrails" },
    "sessions": { "type": "array", "items": { "$ref": "#/$defs/session" } }
  },
  "$defs": {
    "session": {
      "type": "object",
      "additionalProperties": false,
      "required": ["date", "slot", "discipline", "title", "why"],
      "properties": {
        "date": { "type": "string", "format": "date" },
        "slot": { "enum": ["am", "pm", "any"] },
        "discipline": { "enum": ["swim", "bike", "run", "strength", "other", "rest"] },
        "title": {
          "type": "string",
          "description": "The Garmin workout name when there is one: Run · Easy 30'."
        },
        "minutes": { "type": "number", "minimum": 0 },
        "distance_km": { "type": "number", "minimum": 0 },
        "key": { "type": "boolean", "description": "A key session: protect it." },
        "optional": { "type": "boolean", "description": "Left out of the planned hours." },
        "why": { "type": "string", "description": "Why this session, on this day." },
        "details": { "type": "string", "description": "Steps and targets, as Markdown." }
      }
    },
    "guardrails": {
      "type": "object",
      "additionalProperties": false,
      "description": "This week's thresholds, from Guardrails in PLAN.md.",
      "properties": {
        "readiness_floor": { "type": "number", "description": "A morning under this counts." },
        "readiness_window": { "type": "integer", "description": "Mornings looked at." },
        "readiness_hits": { "type": "integer", "description": "Mornings under the floor that fire it." },
        "hrv_days": { "type": "integer", "description": "Days of 7-day HRV under the floor that fire it." },
        "hrv_strain_days": { "type": "integer", "description": "Days that mean sustained strain." },
        "short_night_h": { "type": "number", "description": "Sleep under this before an early start." },
        "acwr_max": { "type": "number" },
        "easy_run_share": { "type": "number", "description": "Least share of run time in Z0-2." },
        "long_run_growth": { "type": "number", "description": "Most growth over the longest run of 30 days." }
      }
    }
  }
}
```

**Check it:**

```bash
python3 -m json.tool schema/plan-week.schema.json > /dev/null && echo ok
```

### Step A2 — The checker: `training_data.plan`

Two paths in `src/training_data/config.py`. Add them under the `TABLES` line:

```python
TABLES = REPO / "tables"
PLAN = REPO / "plan"                    # one week file per Monday: plan/2026-11-30.json
SCHEMA = REPO / "schema"                # JSON Schemas for the files Claude writes
```

The checker validates against the schema with `jsonschema`, then checks what a schema can't
express: the week starts on a Monday, the file is named after that Monday, and every session
falls inside the week. It exits non-zero on any problem, so Claude knows to fix the file.

```bash
uv add jsonschema        # 4.26.0 on 2026-11-28; pyproject.toml gains "jsonschema>=4.26.0"
```

`src/training_data/plan.py`:

```python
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
```

**Check it:**

```bash
uv run python -m training_data.plan; echo "exit $?"
```

Expect only `exit 0`. There is no `plan/` folder yet, so there is nothing to check.

### Step A3 — The first week file: W4

W4 is the week you're in (23–29 Nov), written from **This week** in `PLAN.md` and the workout
names on your Garmin calendar. It gives the app a real week to show while you build it. W5
comes from tomorrow's review.

`plan/2026-11-23.json`:

```json
{
  "$schema": "../schema/plan-week.schema.json",
  "week_of": "2026-11-23",
  "label": "W4",
  "phase": "Recover and test",
  "focus": "Recover from the Galaxy Run and set up the trainer, then test: the swim benchmark on Saturday and the FTP test on Sunday.",
  "guardrails": {
    "readiness_floor": 30,
    "readiness_window": 5,
    "readiness_hits": 3,
    "hrv_days": 3,
    "hrv_strain_days": 7,
    "short_night_h": 5,
    "acwr_max": 1.5,
    "easy_run_share": 0.75,
    "long_run_growth": 0.1
  },
  "sessions": [
    {
      "date": "2026-11-23",
      "slot": "any",
      "discipline": "rest",
      "title": "Rest",
      "why": "The day after the half marathon."
    },
    {
      "date": "2026-11-24",
      "slot": "pm",
      "discipline": "bike",
      "title": "Ride · Easy spin 45'",
      "minutes": 45,
      "optional": true,
      "why": "Set up the trainer and get a first easy spin on it.",
      "details": "Zwift records, with the crank meter as its power source. Under ~115 W."
    },
    {
      "date": "2026-11-24",
      "slot": "pm",
      "discipline": "strength",
      "title": "Strength · Upper A light",
      "minutes": 45,
      "why": "Keep the upper-body habit while you recover.",
      "details": "Upper A at 2 sets per exercise."
    },
    {
      "date": "2026-11-25",
      "slot": "pm",
      "discipline": "swim",
      "title": "Swim · Lesson",
      "minutes": 90,
      "why": "The fixed Wednesday lesson.",
      "details": "If stairs still hurt (the outside of the left knee), see a physio."
    },
    {
      "date": "2026-11-26",
      "slot": "pm",
      "discipline": "run",
      "title": "Run · Easy 30'",
      "minutes": 30,
      "why": "The first run after the race, only if stairs are pain-free.",
      "details": "HR ≤ 150. Skip it if anything is sore."
    },
    {
      "date": "2026-11-26",
      "slot": "pm",
      "discipline": "strength",
      "title": "Strength · Legs light",
      "minutes": 30,
      "why": "Learn the Legs lifts at an easy weight before Base starts.",
      "details": "2×8 each: goblet squat, Romanian deadlift, split squat, leg curl, calf raises."
    },
    {
      "date": "2026-11-27",
      "slot": "am",
      "discipline": "bike",
      "title": "Ride · Z2 60' + 3×1' hard",
      "minutes": 60,
      "why": "Rehearse Sunday's test setup on the trainer.",
      "details": "Under ~115 W and HR ≤ 147 outside the 3×1 min. Set Zwift's power display to the 3-second average and its FTP to 140 W, and open the FTP Test [Standard] preview."
    },
    {
      "date": "2026-11-27",
      "slot": "pm",
      "discipline": "swim",
      "title": "Swim · Lesson",
      "minutes": 90,
      "why": "The fixed Friday lesson."
    },
    {
      "date": "2026-11-28",
      "slot": "am",
      "discipline": "run",
      "title": "Run · Easy 30'",
      "minutes": 30,
      "why": "Easy legs the day before the FTP test."
    },
    {
      "date": "2026-11-28",
      "slot": "pm",
      "discipline": "swim",
      "title": "Swim · Benchmark",
      "minutes": 45,
      "key": true,
      "why": "A starting point for the swim before Base.",
      "details": "Hand-time all three: the longest continuous freestyle at an easy effort, a 100 m freestyle, a 200 m breaststroke. Lights-out 21:30."
    },
    {
      "date": "2026-11-29",
      "slot": "am",
      "discipline": "bike",
      "title": "Ride · FTP Test [Standard]",
      "minutes": 45,
      "key": true,
      "why": "The first tested FTP. Every bike target in Base comes from it.",
      "details": "Zwift's FTP Test [Standard], after a full night with no 04:30 alarm. Start the 20 min at about 140 W. Any one of under 5 h of sleep, 7-day HRV under the floor or readiness under 30: ride 60–90 min Z2 instead and test on Tue 1 Dec."
    },
    {
      "date": "2026-11-29",
      "slot": "am",
      "discipline": "run",
      "title": "Run · Jog 10'",
      "minutes": 10,
      "why": "Loosen up straight after the test."
    }
  ]
}
```

**Check it:**

```bash
uv run python -m training_data.plan
```

```
✓ 2026-11-23.json  W4 (Recover and test): 11 sessions, 2 key, 7.9 h planned
```

Then break a copy on purpose, to see a failure:

```bash
sed 's/"2026-11-23",/"2026-11-24",/' plan/2026-11-23.json > /tmp/2026-11-23.json
uv run python -m training_data.plan /tmp/2026-11-23.json; echo "exit $?"
```

```
✗ 2026-11-23.json
    week_of 2026-11-24 is a Tuesday, not a Monday
    the file should be named 2026-11-24.json
exit 1
```

### Step A4 — Tell Claude: `CLAUDE.md`

Claude writes the week files, so the brief has to say how. Five edits.

**1.** In **Where the data lives**, add a row under the `raw/wellness/…` row:

```markdown
| `plan/YYYY-MM-DD.json` | one week of the plan as data, named by its Monday | what the app shows; see **Week files** |
```

**2.** In **Reading the numbers**, under the `duration_min` bullet:

```markdown
- `fit` is the session's FIT file name. It lives in `raw/activities/YYYY/MM/`, where YYYY and MM
  are its first six digits; the app finds the file through it.
```

**3.** In **Working style**, replace the last bullet with:

```markdown
- At the end of a review, append what we found and agreed to `LOG.md` under a dated heading, and
  write or update the week file (**Week files**). The next sync commits both.
```

**4.** A new section, just before **Housekeeping**:

```markdown
## Week files

The app (training-hub) shows the plan from data, not from `PLAN.md`. At every review that sets a
week, write that week to `plan/<monday>.json`, named by the Monday it starts on:
`plan/2026-11-30.json`. `PLAN.md` stays the narrative.

- The format is `schema/plan-week.schema.json`; `plan/2026-11-23.json` (W4) is a worked example.
- `label` is the plan's own name for the week ("W5"), never the ISO week number.
- One entry per session, a rest day included (`"discipline": "rest"`). A brick is two entries:
  the ride, then the run.
- `title` is the Garmin workout name when there is one (`Run · 3×2 km @ HMP`), so the week file,
  the calendar and the watch say the same thing.
- `why` is one or two sentences on why this session, on this day: the app shows it on Today.
  `details` holds steps and targets, in Markdown.
- `minutes` drives the planned hours; mark a session `optional` to leave it out of them. Mark the
  `key` sessions. Give a long run its `distance_km`, so the long-run guardrail can check it.
- `guardrails` carries the week's thresholds from **Guardrails** in `PLAN.md`. When one changes
  there, change it here.
- A week that changes mid-week is rewritten in place. Check every file you write:
  `uv run python -m training_data.plan plan/2026-11-30.json`
```

**5.** In **Housekeeping**, a last bullet:

```markdown
- The app reads `tables/` columns by name and every file in `plan/`. Add columns freely; rename
  or remove one only together with the app.
```

### Step A5 — The `fit` column

The app finds a session's FIT file from its name, and the activity JSON already holds the name
under `fit`, so the column is one plain path. In `ACTIVITY_COLUMNS` in
`src/training_data/tables.py`, under `activity_id`:

```python
    "activity_id":      "summary.activityId",
    "fit":              "fit",          # file name in raw/activities/YYYY/MM/, or empty
```

**Check it:**

```bash
uv run python -m training_data.tables
uv run python -c "
import csv
from pathlib import Path
rows = list(csv.DictReader(open('tables/activities-2026.csv')))
missing = [r['fit'] for r in rows if r['fit'] and not (Path('raw/activities') / r['fit'][:4] / r['fit'][4:6] / r['fit']).exists()]
print(len(rows), 'rows,', sum(1 for r in rows if not r['fit']), 'without a FIT,', len(missing), 'that do not resolve')"
```

On 2026-11-28 it printed `256 rows, 0 without a FIT, 0 that do not resolve`. Your row count
will be higher; the two zeros should not change. A manual activity typed into Connect has no
FIT, and that row's `fit` is empty.

Don't stage `tables/`: the next sync on `main` commits the new column.

### Step A6 — `bin/sync.sh` commits `plan/`

Week files are published the way `LOG.md` is. Change the `DATA` line:

```bash
DATA=(raw tables LOG.md plan)     # the only paths this script ever commits
```

`plan/` must exist, or `git add` stops the run. A3 created it. *Not run for real:* the rest of
the script is unchanged, and this is the line it stages from.

### Step A7 — `.nojekyll`, `README.md`, the PR

GitHub Pages runs Jekyll by default, and Jekyll skips some files and rewrites others. An empty
`.nojekyll` turns it off:

```bash
touch .nojekyll
```

`README.md`, four edits:

**1.** In the layout tree, under the `.gitignore` line:

```
├── .nojekyll                # GitHub Pages: serve every file as it is
```

**2.** Under the `docs/` line:

```
├── plan/                    # the plan as data, one week per file: <monday>.json
├── schema/                  # JSON Schema for the week files
```

**3.** Under `src/training_data/`, `fit.py` stops being the last entry:

```
│       ├── fit.py           # read one FIT file on demand
│       └── plan.py          # check the week files against the schema
```

**4.** The **Sync** row of the Pipeline table, and a new section at the end:

```markdown
| Sync | `bin/sync.sh` | Runs both, then commits `raw/`, `tables/`, `LOG.md` and `plan/` on `main` and pushes. |
```

```markdown
## Published

GitHub Pages serves this repo as it is on `main`, at
`https://anaverage-enri.github.io/training-data/` (Settings → Pages → Deploy from a branch →
`main`, `/ (root)`). `.nojekyll` turns Jekyll off, so every file is served as it is. The app,
[training-hub](https://github.com/anaverage-enri/training-hub), reads the tables, the FIT files,
the week files and the Markdown from there, so a sync reaches it within minutes.
```

Commit by path, push, open the PR, merge:

```bash
git add docs schema plan .nojekyll \
        src/training_data/config.py src/training_data/plan.py src/training_data/tables.py \
        bin/sync.sh CLAUDE.md README.md pyproject.toml uv.lock
git commit -m "feat: week files, fit column, publish on Pages"
git push
```

After the merge, run `./bin/sync.sh` once on `main`, so the new `fit` column is committed now
rather than at 22:30.

### Step A8 — Turn Pages on (on GitHub; not run for real)

On GitHub, open `training-data`, then **Settings → Pages → Build and deployment**:
- **Source:** Deploy from a branch
- **Branch:** `main`, `/ (root)`

Save. The first publish takes a minute or two, and every push after that republishes on its
own.

**Check it:**

```bash
curl -sI https://anaverage-enri.github.io/training-data/tables/daily-2026.csv | head -1
curl -s https://anaverage-enri.github.io/training-data/plan/2026-11-23.json | head -4
```

Expect `HTTP/2 200`, then the top of the W4 file. A 404 on the first line a minute after saving
means the publish hasn't finished. The **Actions** tab shows its progress as
*pages build and deployment*.

---

## Part 4 — Part B: `training-hub`

Prerequisites:
- Node 24 through nodenv: 24.22.1 is installed.
- `training-data` cloned at `~/Personal/Projects/training-data`, which it is.

The app goes next to it, at `~/Personal/Projects/training-hub`, because it reads the sibling
folder in development and in its tests.

**`git add -A` is fine in this repo:** it holds no data.

### Step B1 — Scaffold and install

```bash
cd ~/Personal/Projects
npx create-vite@9.4.0 training-hub --template vue-ts --no-interactive --no-immediate --no-devtools
cd training-hub
echo 24.22.1 > .node-version
npm install
npm install vue-router d3-dsv @garmin/fitsdk @observablehq/plot markdown-it zod
npm install -D @types/d3-dsv @types/markdown-it vitest vite-plugin-pwa @vite-pwa/assets-generator
npm pkg set scripts.test="vitest run"
git init -b main
git add -A && git commit -m "chore: scaffold with create-vite"
```

What each package is for:

| Package | For |
|---|---|
| `vue-router` | the six screens and their URLs |
| `d3-dsv` | parsing the CSVs; activity names hold commas, so a real CSV parser |
| `@garmin/fitsdk` | Garmin's own FIT decoder, the JavaScript twin of `garmin-fit-sdk` |
| `@observablehq/plot` | the charts |
| `markdown-it` | rendering `PLAN.md`, `LOG.md` and a session's details |
| `zod` | reading a week file into checked, typed data |
| `vitest` | the tests |
| `vite-plugin-pwa`, `@vite-pwa/assets-generator` | the service worker, the manifest and the icons |

On 2026-11-28 that installed vue 3.5.46, vite 8.4.0, vue-router 5.5.3, typescript 6.0.3,
@garmin/fitsdk 21.222.0, @observablehq/plot 0.6.19, zod 4.6.7, vitest 5.1.2 and
vite-plugin-pwa 2.0.0. Newer patch releases are fine.

**Check it:** `npm run build` ends with `✓ built in …`.

### Step B2 — `vite.config.ts`: the data at the same path

In production the app is at `/training-hub/` and reads `/training-data/`. In development, a
small middleware serves the sibling clone at that same path, so no code knows which it got.

A missing file must be a real 404, as on Pages: otherwise Vite would answer a week with no file
with `index.html`. The `startsWith` check refuses a path that climbs out of the folder.

`vite.config.ts`, replacing the scaffold's:

```ts
import vue from '@vitejs/plugin-vue'
import { createReadStream, existsSync, statSync } from 'node:fs'
import { extname, join, resolve, sep } from 'node:path'
import type { Connect } from 'vite'
import { defineConfig } from 'vite'

// The app lives at <you>.github.io/training-hub/ and reads <you>.github.io/training-data/.
// Locally, this middleware serves the sibling clone at the same path: same code, no CORS,
// and a week file Claude just wrote shows up before it is synced.
const DATA_DIR = resolve(process.env.TRAINING_DATA_DIR ?? '../training-data')
const TYPES: Record<string, string> = {
  '.csv': 'text/csv; charset=utf-8',
  '.json': 'application/json',
  '.md': 'text/markdown; charset=utf-8',
}

const serveData: Connect.NextHandleFunction = (req, res) => {
  const path = join(DATA_DIR, decodeURIComponent((req.url ?? '/').split('?')[0]))
  if (!path.startsWith(DATA_DIR + sep) || !existsSync(path) || !statSync(path).isFile()) {
    res.statusCode = 404 // like Pages: a week with no file is a 404, never index.html
    res.end()
    return
  }
  res.setHeader('Content-Type', TYPES[extname(path)] ?? 'application/octet-stream')
  createReadStream(path).pipe(res)
}

export default defineConfig({
  base: '/training-hub/',
  build: { chunkSizeWarningLimit: 1000 }, // the chart chunk is ~700 kB and loads only with Trends and Session
  plugins: [
    vue(),
    {
      name: 'training-data',
      configureServer: (server) => void server.middlewares.use('/training-data', serveData),
      configurePreviewServer: (server) => void server.middlewares.use('/training-data', serveData),
    },
  ],
})
```

**Check it**, with `npm run dev` running in another terminal:

```bash
curl -s -o /dev/null -w "%{http_code} %{content_type}\n" http://localhost:5173/training-data/tables/daily-2026.csv
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:5173/training-data/plan/2030-01-07.json
```

Expect `200 text/csv; charset=utf-8`, then `404`.

### Step B3 — The data layer

Six small modules: one reads files, then one per kind of file. Each one only reads and types;
nothing here computes.

`src/config.ts`: the three values you might ever change.

```ts
/** Where training-data is served: GitHub Pages in production, the dev server locally (vite.config.ts). */
export const DATA = '/training-data/'

/** The first year with tables. The Garmin record starts on 29 May 2026. */
export const FIRST_YEAR = 2026

/** The A race. Change it when the season changes. */
export const RACE = { name: 'Ironman 70.3 Da Nang', date: '2027-05-09' }
```

`src/data/fetch.ts`: one request per file per app session. A 404 is `null`, meaning not
written yet, not an error.

```ts
import { DATA } from '../config'

/** A file from training-data as text, or null when it doesn't exist yet. Other failures throw. */
export async function getText(path: string): Promise<string | null> {
  const res = await fetch(DATA + path)
  if (res.status === 404) return null
  if (!res.ok) throw new Error(`${path}: HTTP ${res.status}`)
  return res.text()
}

/** A binary file from training-data, such as a FIT file. */
export async function getBytes(path: string): Promise<ArrayBuffer> {
  const res = await fetch(DATA + path)
  if (!res.ok) throw new Error(`${path}: HTTP ${res.status}`)
  return res.arrayBuffer()
}

const cache = new Map<string, Promise<unknown>>()

/** Load once per app session: every screen that asks for `key` shares one request. Failures are not kept. */
export function cached<T>(key: string, load: () => Promise<T>): Promise<T> {
  let hit = cache.get(key) as Promise<T> | undefined
  if (!hit) {
    hit = load().catch((error: unknown) => {
      cache.delete(key)
      throw error
    })
    cache.set(key, hit)
  }
  return hit
}
```

`src/data/tables.ts`. Every year's CSV, parsed into typed rows, with a blank cell as `null`.
Only the columns the app uses are typed; the others are still on each row. `parseTable` is
exported for the tests.

```ts
import { csvParse } from 'd3-dsv'
import { FIRST_YEAR } from '../config'
import { cached, getText } from './fetch'

type N = number | null

/** One session: a row of tables/activities-YYYY.csv. Only the columns the app uses are typed. */
export interface Activity {
  date: string
  start: string
  activity_id: string
  fit: string | null
  name: string | null
  sport: string
  duration_min: number
  distance_km: N
  elevation_m: N
  speed_kmh: N
  avg_hr: N
  max_hr: N
  load: N
  te_aerobic: N
  te_anaerobic: N
  z0_min: N
  z1_min: N
  z2_min: N
  z3_min: N
  z4_min: N
  z5_min: N
  avg_power: N
  norm_power: N
  cadence: N
  weather_feels_c: N
  rpe: N
  feel: N
}

/** One day: a row of tables/daily-YYYY.csv. */
export interface Day {
  date: string
  sleep_score: N
  sleep_h: N
  hrv: N
  hrv_7d: N
  hrv_baseline_low: N
  hrv_baseline_high: N
  rhr: N
  rhr_7d: N
  readiness: N
  readiness_level: string | null
  training_status: string | null
  acwr: N
  vo2max_run: N
  vo2max_bike: N
  pred_hm: string | null
}

/** Columns that hold text. Every other column is a number. */
const TEXT = new Set([
  'date', 'start', 'activity_id', 'fit', 'name', 'sport', 'te_label',
  'sleep_quality', 'hrv_status', 'readiness_level', 'readiness_feedback', 'training_status',
  'acwr_status', 'load_focus', 'pred_5k', 'pred_10k', 'pred_hm', 'pred_marathon',
])

/**
 * Parse one table. A blank cell becomes null: Garmin has no value, which is not zero.
 * Exported for the tests, which read the files from disk.
 */
export function parseTable<Row extends object>(text: string): Row[] {
  return csvParse(text, (row) => {
    const out: Record<string, string | number | null> = {}
    for (const [key, value] of Object.entries(row)) {
      out[key] = !value ? null : TEXT.has(key) ? value : Number(value)
    }
    return out as Row
  })
}

/** Every year's file, oldest first. A year with no file yet is skipped. */
async function loadAll<Row extends object>(prefix: 'activities' | 'daily'): Promise<Row[]> {
  const years = Array.from({ length: new Date().getFullYear() - FIRST_YEAR + 1 }, (_, i) => FIRST_YEAR + i)
  const texts = await Promise.all(years.map((year) => getText(`tables/${prefix}-${year}.csv`)))
  return texts.flatMap((text) => (text === null ? [] : parseTable<Row>(text)))
}

export const activities = () => cached('activities', () => loadAll<Activity>('activities'))
export const days = () => cached('days', () => loadAll<Day>('daily'))
```

`src/data/plan.ts`: the week file through `zod`. It mirrors the JSON Schema of Step A1. The
`prefault` fills in `PLAN.md`'s thresholds when a file leaves the `guardrails` block out.

```ts
import { z } from 'zod'
import { cached, getText } from './fetch'

// Mirrors schema/plan-week.schema.json in training-data: change the two together.
// The Python check there is strict; this side only has to read what passed it.

export const Session = z.object({
  date: z.iso.date(),
  slot: z.enum(['am', 'pm', 'any']),
  discipline: z.enum(['swim', 'bike', 'run', 'strength', 'other', 'rest']),
  title: z.string(),
  minutes: z.number().optional(),
  distance_km: z.number().optional(),
  key: z.boolean().default(false),
  optional: z.boolean().default(false),
  why: z.string(),
  details: z.string().optional(),
})

/** The defaults are the Guardrails section of PLAN.md, for a week file that leaves one out. */
export const Guardrails = z.object({
  readiness_floor: z.number().default(30),
  readiness_window: z.number().default(5),
  readiness_hits: z.number().default(3),
  hrv_days: z.number().default(3),
  hrv_strain_days: z.number().default(7),
  short_night_h: z.number().default(5),
  acwr_max: z.number().default(1.5),
  easy_run_share: z.number().default(0.75),
  long_run_growth: z.number().default(0.1),
})

export const Week = z.object({
  week_of: z.iso.date(),
  label: z.string(),
  phase: z.string(),
  focus: z.string().optional(),
  hours: z.object({ low: z.number(), high: z.number() }).optional(),
  guardrails: Guardrails.prefault({}), // prefault: an absent block still gets the defaults
  sessions: z.array(Session),
})

export type Session = z.infer<typeof Session>
export type Guardrails = z.infer<typeof Guardrails>
export type Week = z.infer<typeof Week>

/** The thresholds to use for a week with no file. */
export const defaultGuardrails = (): Guardrails => Guardrails.parse({})

/** plan/<monday>.json, checked. Null when Claude hasn't written that week. */
export const week = (monday: string) =>
  cached(`plan/${monday}`, async () => {
    const text = await getText(`plan/${monday}.json`)
    return text === null ? null : Week.parse(JSON.parse(text))
  })
```

`src/data/docs.ts`:

```ts
import { cached, getText } from './fetch'

/** One of the coaching documents at the root of training-data, as Markdown. */
export const markdown = (name: 'PLAN.md' | 'LOG.md' | 'ATHLETE.md') =>
  cached(name, async () => (await getText(name)) ?? '')
```

`src/data/fit.ts`. Decoding uses the same options as `fit.py`.
- `bucket` averages the samples by elapsed time, not by position, as `fit.py`'s `stream()` does.
- `speedAtHr` is `PLAN.md`'s aerobic-trend reading.

```ts
import { Decoder, Stream } from '@garmin/fitsdk'
import { getBytes } from './fetch'

/** One sample as the watch wrote it, seconds from the start. */
export interface Sample {
  sec: number
  hr: number | null
  kmh: number | null
  watts: number | null
}

export interface Lap {
  min: number
  km: number | null
  kmh: number | null
  hr: number | null
  watts: number | null
}

export interface Fit {
  samples: Sample[]
  laps: Lap[]
}

/** raw/activities/YYYY/MM/<name>. The folder is the first six digits of the name. */
export const fitPath = (name: string) => `raw/activities/${name.slice(0, 4)}/${name.slice(4, 6)}/${name}`

const kmh = (metresPerSecond: number | undefined) => (metresPerSecond == null ? null : metresPerSecond * 3.6)

/** Decode a FIT file with Garmin's own SDK, the same one fit.py uses in Python. */
export function decode(bytes: ArrayBuffer): Fit {
  const { messages, errors } = new Decoder(Stream.fromArrayBuffer(bytes)).read({
    applyScaleAndOffset: true, // raw integers -> real units: bpm, watts, m/s
    expandComponents: true, // unpack packed fields such as enhanced speed
    convertDateTimesToDates: true, // FIT timestamps -> Date
    mergeHeartRates: true, // fold the chest strap's HR messages into the records
  })
  if (errors.length) throw errors[0]

  const records = (messages.recordMesgs ?? []).filter((r) => r.timestamp instanceof Date)
  const t0 = records.length ? (records[0].timestamp as Date).getTime() : 0
  const samples = records.map((r) => ({
    sec: ((r.timestamp as Date).getTime() - t0) / 1000,
    hr: r.heartRate ?? null,
    kmh: kmh(r.enhancedSpeed ?? r.speed),
    watts: r.power ?? null,
  }))

  const laps = (messages.lapMesgs ?? [])
    .map((l) => ({
      min: (l.totalTimerTime ?? 0) / 60,
      km: l.totalDistance == null ? null : l.totalDistance / 1000,
      kmh: kmh(l.enhancedAvgSpeed ?? l.avgSpeed),
      hr: l.avgHeartRate ?? null,
      watts: l.avgPower ?? null,
    }))
    .filter((lap) => lap.min >= 0.1) // a lap under 6 s is the stop button just after an auto-lap
  return { samples, laps }
}

/** Not cached in memory: a long ride decodes to tens of thousands of samples. The service worker keeps the bytes. */
export const fit = async (name: string) => decode(await getBytes(fitPath(name)))

export interface Point {
  min: number
  hr: number | null
  kmh: number | null
  watts: number | null
}

/**
 * Average the samples into buckets of `every` seconds of elapsed time, for charts.
 * By time, not by position: samples are not evenly spaced (fit.py's stream() does the same).
 */
export function bucket(samples: Sample[], every = 10): Point[] {
  const groups = new Map<number, Sample[]>()
  for (const s of samples) {
    const n = Math.floor(s.sec / every)
    groups.set(n, [...(groups.get(n) ?? []), s])
  }
  const mean = (values: (number | null)[]) => {
    const real = values.filter((v): v is number => v != null)
    return real.length ? real.reduce((a, b) => a + b, 0) / real.length : null
  }
  return [...groups].map(([n, group]) => ({
    min: (n * every) / 60,
    hr: mean(group.map((s) => s.hr)),
    kmh: mean(group.map((s) => s.kmh)),
    watts: mean(group.map((s) => s.watts)),
  }))
}

/**
 * PLAN.md's aerobic trend: average speed while HR is in [lo, hi], over the first `firstMin` minutes.
 * Null when fewer than `minSamples` samples qualify.
 */
export function speedAtHr(samples: Sample[], lo = 150, hi = 155, firstMin = 30, minSamples = 60): number | null {
  const hits = samples.filter((s) => s.sec <= firstMin * 60 && s.hr != null && s.hr >= lo && s.hr <= hi && s.kmh)
  if (hits.length < minSamples) return null
  return hits.reduce((sum, s) => sum + (s.kmh ?? 0), 0) / hits.length
}
```

**Check it:** `npx vue-tsc -b` prints nothing.

### Step B4 — The logic

Pure functions of the data and a date. Nothing reads the clock, so every one of them is testable
on any day, including 24 Nov.

`src/lib/dates.ts`: dates stay `YYYY-MM-DD` strings, as in the tables.

```ts
// Dates are 'YYYY-MM-DD' strings, as in the tables. The arithmetic runs in UTC so the
// device's time zone can never move a day.

const DAY = 86_400_000
const parse = (day: string) => Date.parse(`${day}T00:00:00Z`)
const format = (ms: number) => new Date(ms).toISOString().slice(0, 10)

/** Today's date on this device, in local time. */
export function today(): string {
  const now = new Date()
  return format(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()))
}

export const addDays = (day: string, n: number) => format(parse(day) + n * DAY)
export const daysBetween = (from: string, to: string) => Math.round((parse(to) - parse(from)) / DAY)

/** The Monday on or before `day`. */
export function mondayOf(day: string): string {
  const weekday = (new Date(parse(day)).getUTCDay() + 6) % 7 // Monday 0 ... Sunday 6
  return addDays(day, -weekday)
}

/** The seven dates of the week that starts on `monday`. */
export const weekDates = (monday: string) => Array.from({ length: 7 }, (_, i) => addDays(monday, i))

/** 'Mon 24 Nov'. */
export const label = (day: string, options: Intl.DateTimeFormatOptions = { weekday: 'short', day: 'numeric', month: 'short' }) =>
  new Date(parse(day)).toLocaleDateString('en-GB', { ...options, timeZone: 'UTC' })

/** A local-midnight Date, for chart axes. */
export const asDate = (day: string) => new Date(`${day}T00:00:00`)
```

`src/lib/sports.ts`: the sport groups from `CLAUDE.md`. The order of `DISCIPLINES` is also the
colour order.

```ts
/** Garmin's sport keys grouped into the plan's disciplines, as CLAUDE.md groups them. */
export type Discipline = 'swim' | 'bike' | 'run' | 'strength' | 'other'

const BY_SPORT: Record<string, Discipline> = {
  lap_swimming: 'swim',
  open_water_swimming: 'swim',
  cycling: 'bike', // on the watch, to 16 Oct 2026
  road_biking: 'bike', // the Edge 540, outdoors
  virtual_ride: 'bike', // Zwift on the trainer
  running: 'run',
  treadmill_running: 'run',
  strength_training: 'strength',
}

export const discipline = (sport: string): Discipline => BY_SPORT[sport] ?? 'other'

/** Fixed order. It is also the chart colour order, --series-1 to --series-5: never reorder it. */
export const DISCIPLINES: { key: Discipline; label: string }[] = [
  { key: 'swim', label: 'Swim' },
  { key: 'bike', label: 'Bike' },
  { key: 'run', label: 'Run' },
  { key: 'strength', label: 'Strength' },
  { key: 'other', label: 'Other' },
]

export const color = (d: Discipline) => `var(--series-${DISCIPLINES.findIndex((x) => x.key === d) + 1})`
```

`src/lib/format.ts`:

```ts
import type { Discipline } from './sports'

/** Minutes as h:mm: 95 -> '1:35'. A blank (null) shows as a dash: Garmin has no value. */
export function hm(minutes: number | null | undefined): string {
  if (minutes == null) return '–'
  const m = Math.round(minutes)
  return `${Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')}`
}

/** Decimal minutes as m:ss: 6.1 -> '6:06'. */
export function mss(minutes: number): string {
  let m = Math.floor(minutes)
  let s = Math.round((minutes - m) * 60)
  if (s === 60) [m, s] = [m + 1, 0]
  return `${m}:${String(s).padStart(2, '0')}`
}

/** Speed the way each sport reads it: run pace per km, swim pace per 100 m, ride km/h. */
export function speed(d: Discipline, kmh: number | null | undefined): string {
  if (!kmh) return '–'
  if (d === 'run') return `${mss(60 / kmh)} /km`
  if (d === 'swim') return `${mss(6 / kmh)} /100 m`
  return `${kmh.toFixed(1)} km/h`
}

export const n0 = (x: number | null | undefined, unit = '') => (x == null ? '–' : `${Math.round(x)}${unit}`)
export const n1 = (x: number | null | undefined, unit = '') => (x == null ? '–' : `${x.toFixed(1)}${unit}`)

/** Garmin's feel, 0-100, in its own words: 0 very weak, 25 weak, 50 normal, 75 strong, 100 very strong. */
export const feelWord = (feel: number) => ['very weak', 'weak', 'normal', 'strong', 'very strong'][Math.round(feel / 25)]

/** A race prediction, 'h:mm:ss', as minutes. */
export function clockMinutes(clock: string | null): number | null {
  if (!clock) return null
  const [h, m, s] = clock.split(':').map(Number)
  return h * 60 + m + s / 60
}
```

`src/lib/week.ts`. Planned against done: same day, same discipline, and where there are two
candidates, the one closest to the planned minutes. That's why Tuesday's 45-minute spin matches
*Easy Spin* and not the 5-minute trainer test.

```ts
import type { Session, Week } from '../data/plan'
import type { Activity } from '../data/tables'
import { addDays } from './dates'
import { DISCIPLINES, discipline, type Discipline } from './sports'

export type Status = 'done' | 'missed' | 'today' | 'upcoming' | 'rest'

export interface Row {
  session: Session
  status: Status
  activity?: Activity
}

/** The activities from `from` to `to`, both included. */
export const between = (activities: Activity[], from: string, to: string) =>
  activities.filter((a) => a.date >= from && a.date <= to)

/**
 * Pair each planned session with one done the same day in the same discipline. When there are
 * several, take the one closest to the planned minutes, so a 5-minute test spin doesn't stand in
 * for the 45-minute ride.
 */
export function match(week: Week, activities: Activity[], today: string): { rows: Row[]; extras: Activity[] } {
  const done = between(activities, week.week_of, addDays(week.week_of, 6))
  const used = new Set<Activity>()

  const rows = week.sessions.map((session): Row => {
    if (session.discipline === 'rest') return { session, status: 'rest' }
    const target = session.minutes ?? Infinity
    const candidates = done.filter(
      (a) => !used.has(a) && a.date === session.date && discipline(a.sport) === session.discipline,
    )
    const activity = candidates.sort(
      (a, b) => Math.abs(a.duration_min - target) - Math.abs(b.duration_min - target),
    )[0]
    if (activity) {
      used.add(activity)
      return { session, status: 'done', activity }
    }
    const status = session.date < today ? 'missed' : session.date === today ? 'today' : 'upcoming'
    return { session, status }
  })

  // Unplanned sessions worth listing: 10 minutes or more, which drops breathwork and test spins.
  const extras = done.filter((a) => !used.has(a) && a.duration_min >= 10)
  return { rows, extras }
}

export interface Totals {
  discipline: Discipline
  label: string
  planned: number // minutes; optional sessions left out
  done: number // minutes
}

/** Minutes per discipline for the week of `monday`, planned against done. */
export function totals(week: Week | null, activities: Activity[], monday: string): Totals[] {
  const done = between(activities, monday, addDays(monday, 6))
  return DISCIPLINES.map(({ key, label }) => ({
    discipline: key,
    label,
    planned: (week?.sessions ?? [])
      .filter((s) => s.discipline === key && !s.optional)
      .reduce((sum, s) => sum + (s.minutes ?? 0), 0),
    done: done.filter((a) => discipline(a.sport) === key).reduce((sum, a) => sum + a.duration_min, 0),
  }))
}

/** Share of run time in Z0-2 (time below zone 1 counts as easy). Null when there was no run. */
export function easyRunShare(activities: Activity[]): { share: number; minutes: number } | null {
  const runs = activities.filter((a) => discipline(a.sport) === 'run')
  const minutes = runs.reduce((sum, a) => sum + a.duration_min, 0)
  if (!minutes) return null
  const easy = runs.reduce((sum, a) => sum + (a.z0_min ?? 0) + (a.z1_min ?? 0) + (a.z2_min ?? 0), 0)
  return { share: easy / minutes, minutes }
}
```

`src/lib/guardrails.ts`. Each rule from **Guardrails** in `PLAN.md`: what it watches, the numbers
behind it today, and what the plan says to do when it fires.

```ts
import type { Guardrails, Week } from '../data/plan'
import type { Activity, Day } from '../data/tables'
import { addDays, mondayOf } from './dates'
import { hm } from './format'
import { discipline } from './sports'
import { between, easyRunShare } from './week'

// The Guardrails section of PLAN.md, checked against Garmin's own columns. The counting is the
// app's: every number shown here is labelled "computed" in the UI.

export interface Check {
  id: string
  fired: boolean
  title: string
  detail: string
  action: string
}

const EASY = 'Next quality session easy; gym at 2 sets.'

/** Days in a row, ending at the latest day up to `today`, with 7-day HRV under the balanced floor. */
export function hrvStreak(days: Day[], today: string): number {
  const upTo = days.filter((d) => d.date <= today)
  let streak = 0
  for (let i = upTo.length - 1; i >= 0; i--) {
    const { hrv_7d, hrv_baseline_low } = upTo[i]
    if (hrv_7d == null || hrv_baseline_low == null || hrv_7d >= hrv_baseline_low) break
    streak++
  }
  return streak
}

export function checks(days: Day[], activities: Activity[], week: Week | null, g: Guardrails, today: string): Check[] {
  const upTo = days.filter((d) => d.date <= today)
  const last = upTo.at(-1)
  const out: Check[] = []

  // 7-day HRV under the floor for 3+ days; 7+ days is sustained strain.
  const streak = hrvStreak(days, today)
  const hrvNow = last?.hrv_7d == null ? 'no HRV yet' : `7-day HRV ${last.hrv_7d} ms against a floor of ${last.hrv_baseline_low}`
  out.push({
    id: 'hrv',
    fired: streak >= g.hrv_days,
    title: '7-day HRV',
    detail: streak ? `${hrvNow}: under it ${streak} days running` : `${hrvNow}: in range`,
    action: EASY,
  })
  const strained = last?.training_status?.startsWith('STRAINED') ?? false
  out.push({
    id: 'strain',
    fired: streak >= g.hrv_strain_days,
    title: 'Sustained strain',
    detail: `${streak} of ${g.hrv_strain_days} days under the HRV floor${strained ? '; Garmin says STRAINED' : ''}`,
    action: 'Start the recovery week now and shift the block by a week.',
  })

  // Readiness under the floor on 3 of the last 5 mornings.
  const mornings = upTo.slice(-g.readiness_window).map((d) => d.readiness)
  const hits = mornings.filter((r) => r != null && r < g.readiness_floor).length
  out.push({
    id: 'readiness',
    fired: hits >= g.readiness_hits,
    title: 'Readiness',
    detail: `Under ${g.readiness_floor} on ${hits} of the last ${mornings.length} mornings (${mornings.map((r) => r ?? '–').join(', ')})`,
    action: EASY,
  })

  // A short night before an early start. sleep_h on today's row is last night.
  const early = (week?.sessions ?? []).filter((s) => s.date === today && s.slot === 'am' && s.discipline !== 'rest')
  const slept = last?.date === today ? last.sleep_h : null
  out.push({
    id: 'short-night',
    fired: slept != null && slept < g.short_night_h && early.length > 0,
    title: 'Short night',
    detail:
      slept == null
        ? 'No sleep data for last night yet'
        : `${slept.toFixed(1)} h last night; ${early.length ? `early start: ${early[0].title}` : 'no early start today'}`,
    action: 'Do the early session easy and shorter. Never pair two short nights with two quality sessions.',
  })

  // Acute:chronic workload ratio.
  out.push({
    id: 'acwr',
    fired: last?.acwr != null && last.acwr > g.acwr_max,
    title: 'ACWR',
    detail: last?.acwr == null ? 'No ratio yet' : `${last.acwr} against a maximum of ${g.acwr_max}`,
    action: "Keep next week's hours flat.",
  })

  // At least 75% of the week's run time in Z0-2.
  const easy = easyRunShare(between(activities, mondayOf(today), today))
  out.push({
    id: 'easy-runs',
    fired: easy != null && easy.share < g.easy_run_share,
    title: 'Easy running',
    detail: easy
      ? `${Math.round(easy.share * 100)}% of ${hm(easy.minutes)} run time in Z0–2 this week; at least ${g.easy_run_share * 100}%`
      : 'No runs yet this week',
    action: "Keep the rest of the week's running easy.",
  })

  // No long run more than 10% longer than the longest of the 30 days before it.
  const planned = (week?.sessions ?? []).filter((s) => s.discipline === 'run' && s.distance_km && s.date >= today)
  const over = planned
    .map((s) => {
      const before = between(activities, addDays(s.date, -30), addDays(s.date, -1))
      const longest = Math.max(0, ...before.filter((a) => discipline(a.sport) === 'run').map((a) => a.distance_km ?? 0))
      return { s, longest, cap: longest * (1 + g.long_run_growth) }
    })
    .filter(({ s, cap }) => (s.distance_km ?? 0) > cap)
  out.push({
    id: 'long-run',
    fired: over.length > 0,
    title: 'Long-run growth',
    detail: over.length
      ? over.map(({ s, longest }) => `${s.title}: ${s.distance_km} km against ${longest.toFixed(1)} km in the 30 days before`).join('; ')
      : planned.length
        ? 'Planned runs are within 10% of the longest recent run'
        : 'No planned run distance to check',
    action: 'Cap the run at 10% over the longest of the last 30 days.',
  })

  return out
}
```

`src/lib/markdown.ts`: `html: false`, so Markdown can never inject HTML into the page.

```ts
import MarkdownIt from 'markdown-it'

/** html: false escapes any raw HTML in the documents instead of rendering it. */
const md = new MarkdownIt({ html: false, linkify: true })

export const render = (text: string) => md.render(text)

/** The '## Heading' section of a document, up to the next '## '. Empty when it isn't there. */
export function section(text: string, heading: string): string {
  const parts = text.split(/^## /m)
  const hit = parts.find((p) => p.startsWith(heading))
  return hit ? `## ${hit}` : ''
}

/** LOG.md as entries, newest first as the file has them: '## 2026-11-24 — Title' starts each. */
export function entries(text: string): { title: string; body: string }[] {
  return text
    .split(/^## /m)
    .slice(1)
    .map((part) => {
      const [title, ...rest] = part.split('\n')
      return { title: title.trim(), body: rest.join('\n').replace(/\n---\s*$/, '').trim() }
    })
}
```

**Check it:** `npx vue-tsc -b` prints nothing.

### Step B5 — Tests against your data

The tests read `../training-data` from disk, so they need Part A there: the W4 file (A3) and the
`fit` column (A5). Their expected values come from your logs: the 24 Nov review, the 27 Nov short
night, W4's skipped Upper A, and the Galaxy Run's laps.

`vitest.config.ts`:

```ts
import { defineConfig } from 'vitest/config'

export default defineConfig({ test: { include: ['test/**/*.test.ts'] } })
```

`test/files.ts`:

```ts
// The tests read training-data straight from disk: the sibling clone by default.
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { Week } from '../src/data/plan'
import { parseTable, type Activity, type Day } from '../src/data/tables'

const ROOT = process.env.TRAINING_DATA_DIR ?? '../training-data'

export const read = (path: string) => readFileSync(join(ROOT, path), 'utf8')

export function bytes(path: string): ArrayBuffer {
  const buf = readFileSync(join(ROOT, path))
  return buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength) as ArrayBuffer
}

// Frozen where the expected values were taken, 28 Nov at midday: W4 isn't over, and the sessions
// a later sync adds to it (Saturday's swim, Sunday's test) must not move them.
export const activities = parseTable<Activity>(read('tables/activities-2026.csv')).filter(
  (a) => a.date < '2026-11-28' || (a.date === '2026-11-28' && a.start < '12:00'),
)
export const days = parseTable<Day>(read('tables/daily-2026.csv'))
export const w4 = Week.parse(JSON.parse(read('plan/2026-11-23.json')))
```

`test/data.test.ts`:

```ts
import { describe, expect, it } from 'vitest'
import { bucket, decode, fitPath, speedAtHr } from '../src/data/fit'
import { mss } from '../src/lib/format'
import { activities, bytes, days, w4 } from './files'

const galaxy = activities.find((a) => a.date === '2026-11-22' && a.sport === 'running')!

describe('tables', () => {
  it('parses numbers, text and blanks', () => {
    expect(galaxy.distance_km).toBe(21)
    expect(galaxy.duration_min).toBe(128.1) // 2:08:06
    expect(galaxy.activity_id).toBeTypeOf('string')
    expect(galaxy.fit).toMatch(/^20261122-\d{6}-\d+\.fit$/)
    expect(days.find((d) => d.date === '2026-11-16')!.hrv).toBeNull() // a blank cell is null, not 0
  })
})

describe('week file', () => {
  it('fills in the guardrail defaults and the session flags', () => {
    expect(w4.label).toBe('W4')
    expect(w4.guardrails.readiness_floor).toBe(30)
    expect(w4.sessions[0].key).toBe(false)
  })
})

describe('FIT', () => {
  const fit = decode(bytes(fitPath(galaxy.fit!)))

  it('decodes the Galaxy Run', () => {
    expect(fit.samples.length).toBeGreaterThan(5000)
    expect(fit.laps.length).toBeGreaterThanOrEqual(21) // auto-lap every km
    const km = fit.laps.reduce((sum, l) => sum + (l.km ?? 0), 0)
    expect(km).toBeCloseTo(21, 0)
  })

  it('buckets by elapsed time', () => {
    const points = bucket(fit.samples, 60)
    expect(points.length).toBeGreaterThan(120)
    expect(points.length).toBeLessThan(135)
  })

  it('reads the aerobic trend off an easy long run', () => {
    const lr = activities.find((a) => a.date === '2026-09-27' && a.sport === 'running')! // LR 18KM
    const kmh = speedAtHr(decode(bytes(fitPath(lr.fit!))).samples)!
    expect(mss(60 / kmh)).toBe('7:26')
  })

  it('finds no easy HR in a race', () => {
    expect(speedAtHr(fit.samples)).toBeNull() // raced at 171-178, never 150-155 for long
  })
})
```

`test/logic.test.ts`:

```ts
import { describe, expect, it } from 'vitest'
import { checks, hrvStreak } from '../src/lib/guardrails'
import { easyRunShare, match, totals } from '../src/lib/week'
import { activities, days, w4 } from './files'

const fired = (today: string) =>
  checks(days, activities, w4, w4.guardrails, today)
    .filter((c) => c.fired)
    .map((c) => c.id)

describe('guardrails', () => {
  // LOG.md, 2026-11-24: "readiness under 30 on 4 of the last 5 mornings, and 7-day HRV under the floor for 3+ days".
  it('reproduces the 24 Nov review', () => {
    expect(hrvStreak(days, '2026-11-24')).toBe(4) // under the floor since 21 Nov
    expect(fired('2026-11-24')).toEqual(['hrv', 'readiness'])
    const readiness = checks(days, activities, w4, w4.guardrails, '2026-11-24').find((c) => c.id === 'readiness')!
    expect(readiness.detail).toContain('4 of the last 5')
  })

  it('flags the short night before the Friday ride', () => {
    expect(fired('2026-11-27')).toContain('short-night') // 4.6 h, then Ride · Z2 60' at 07:09
  })

  it('reaches sustained strain on the 7th day', () => {
    expect(fired('2026-11-26')).not.toContain('strain')
    expect(fired('2026-11-27')).toContain('strain')
  })
})

describe('week', () => {
  const { rows, extras } = match(w4, activities, '2026-11-28')
  const status = (title: string, date: string) => rows.find((r) => r.session.title === title && r.session.date === date)?.status

  it('pairs planned with done', () => {
    expect(status("Ride · Easy spin 45'", '2026-11-24')).toBe('done')
    expect(rows.find((r) => r.session.date === '2026-11-24' && r.session.discipline === 'bike')!.activity!.name).toBe('Easy Spin')
    expect(status('Strength · Upper A light', '2026-11-24')).toBe('missed') // skipped, LOG.md 24 Nov
    expect(status("Run · Easy 30'", '2026-11-28')).toBe('done')
    expect(status('Swim · Benchmark', '2026-11-28')).toBe('today')
    expect(status('Ride · FTP Test [Standard]', '2026-11-29')).toBe('upcoming')
    expect(extras).toEqual([]) // breathwork and the 5-minute test spin are left out
  })

  it('totals by discipline', () => {
    const t = Object.fromEntries(totals(w4, activities, '2026-11-23').map((x) => [x.discipline, x]))
    expect(t.bike.planned).toBe(105) // 60 + 45 for the test; the optional spin is out
    expect(t.swim.done).toBeCloseTo(98.7 + 108, 1)
  })

  it('measures easy running', () => {
    const week = activities.filter((a) => a.date >= '2026-11-23' && a.date <= '2026-11-29')
    expect(easyRunShare(week)!.share).toBeCloseTo(0.67, 2) // the Saturday treadmill run held 17 min in Z3
  })
})
```

**Check it:**

```bash
npm test
```

Expect `Tests  12 passed (12)`.

`test/files.ts` freezes the activities at 28 Nov, midday, and every check pins a past day, so new
syncs don't move the results. The exception is Garmin itself: it revises the last 14 days on
every sync. Until about 8 Dec, a revised HRV or readiness value could change the 24 Nov test; if
it fails then, look at the data before the code.

### Step B6 — The shell, and Today

First, clear out the scaffold's demo:

```bash
rm -r src/components/HelloWorld.vue src/assets public/icons.svg public/favicon.svg
```

`index.html`. `viewport-fit=cover` lets the app draw under the iPhone's notch and home bar. The
CSS pads by the safe-area insets.

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
    <title>Training Hub</title>
  </head>
  <body>
    <div id="app"></div>
    <script type="module" src="/src/main.ts"></script>
  </body>
</html>
```

`src/style.css`, replacing the scaffold's.
- The colours are the dataviz reference palette, light and dark, both validated.
- A status colour (good, serious, critical) only ever appears beside a word.

```css
/* Colours are the dataviz reference palette: light, and a dark set stepped for the dark surface. */
:root {
  color-scheme: light dark;
  --page: #f9f9f9;
  --surface: #ffffff;
  --text: #191919;
  --text-2: #666666;
  --grid: #e7e7e7;
  --axis: #c2c2c2;
  --border: rgba(11, 11, 11, 0.1);
  /* Disciplines in fixed order: swim, bike, run, strength, other (src/lib/sports.ts). */
  --series-1: #257de0;
  --series-2: #f47230;
  --series-3: #00b894;
  --series-4: #f2a600;
  --series-5: #ee7fac;
  /* HR zones: Z0 (below zone 1) neutral grey, Z1-Z5 one hue light to dark; the ink is the text on each. */
  --zone-0: #c2c2c2;
  --zone-1: #84b9f3;
  --zone-2: #519ced;
  --zone-3: #257de0;
  --zone-4: #1b64be;
  --zone-5: #0f4a96;
  --zone-ink-0: #0b0b0b;
  --zone-ink-1: #0b0b0b;
  --zone-ink-2: #0b0b0b;
  --zone-ink-3: #ffffff;
  --zone-ink-4: #ffffff;
  --zone-ink-5: #ffffff;
  /* Status: only ever with an icon and a word. */
  --good: #0aac23;
  --serious: #f18a59;
  --critical: #dc3c3d;
  --good-text: #006c10;
}

@media (prefers-color-scheme: dark) {
  :root {
    --page: #0b0b0b;
    --surface: #191919;
    --text: #efefef;
    --text-2: #9c9c9c;
    --grid: #303030;
    --axis: #474747;
    --border: rgba(255, 255, 255, 0.1);
    --series-1: #338ced;
    --series-2: #e76624;
    --series-3: #00a888;
    --series-4: #d28e05;
    --series-5: #e24d8b;
    --zone-0: #474747;
    --zone-1: #b6d5f8;
    --zone-2: #84b9f3;
    --zone-3: #519ced;
    --zone-4: #2370cd;
    --zone-5: #1757ac;
    --zone-ink-0: #ffffff;
    --zone-ink-3: #0b0b0b;
    --good-text: #53c556;
  }
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  background: var(--page);
  color: var(--text);
  font: 15px/1.45 system-ui, -apple-system, 'Segoe UI', sans-serif;
  -webkit-text-size-adjust: 100%;
}

a {
  color: inherit;
}

h1 {
  font-size: 1.6rem;
  margin: 0;
}

h2 {
  font-size: 1.05rem;
  margin: 1.5rem 0 0.5rem;
}

h3 {
  font-size: 0.95rem;
  margin: 0;
}

main {
  max-width: 640px;
  margin: 0 auto;
  padding: calc(env(safe-area-inset-top) + 16px) 16px calc(env(safe-area-inset-bottom) + 80px);
}

.muted {
  color: var(--text-2);
  font-size: 0.85rem;
  margin: 0.15rem 0 0;
}

.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 14px 16px;
  margin: 0 0 12px;
}

.tiles {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr)); /* minmax(0, ...): long notes wrap instead of widening the grid */
  gap: 12px;
  margin-bottom: 12px;
}

.tiles .card {
  margin: 0;
}

.tile-value {
  font-size: 1.5rem;
  font-weight: 600;
  margin-top: 2px;
}

.hero {
  font-size: 3.5rem;
  font-weight: 600;
  line-height: 1;
}

.pill {
  display: inline-flex;
  gap: 4px;
  align-items: center;
  font-size: 0.75rem;
  font-weight: 600;
  padding: 1px 8px;
  border-radius: 999px;
  border: 1px solid var(--border);
  white-space: nowrap;
}

.pill::before {
  content: '';
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--axis);
}

.pill.good::before {
  background: var(--good);
}

.pill.serious::before {
  background: var(--serious);
}

.pill.critical::before {
  background: var(--critical);
}

.row {
  display: flex;
  gap: 8px;
  align-items: baseline;
  justify-content: space-between;
}

.swatch {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 2px;
  margin-right: 6px;
}

.meter {
  height: 8px;
  border-radius: 4px;
  background: var(--grid);
  overflow: hidden;
  margin: 4px 0 10px;
}

.meter > div {
  height: 100%;
  border-radius: 4px;
}

.scroll {
  overflow-x: auto;
}

table {
  border-collapse: collapse;
  width: 100%;
  font-size: 0.85rem;
}

th,
td {
  text-align: right;
  padding: 4px 6px;
  border-bottom: 1px solid var(--grid);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}

th:first-child,
td:first-child {
  text-align: left;
}

th {
  color: var(--text-2);
  font-weight: 500;
}

details > summary {
  cursor: pointer;
  color: var(--text-2);
  font-size: 0.85rem;
  margin-top: 6px;
}

.segmented {
  display: inline-flex;
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
  margin-bottom: 12px;
}

.segmented button {
  border: 0;
  background: transparent;
  color: var(--text-2);
  font: inherit;
  font-size: 0.85rem;
  padding: 6px 12px;
}

.segmented button.on {
  background: var(--surface);
  color: var(--text);
  font-weight: 600;
}

.prose {
  font-size: 0.92rem;
  overflow-wrap: anywhere;
}

.prose > :first-child {
  margin-top: 0;
}

.prose table {
  display: block;
  overflow-x: auto;
}

.prose td,
.prose th {
  white-space: normal;
  text-align: left;
  min-width: 6rem;
}

.plot svg {
  display: block;
  overflow: visible;
}

nav.tabs {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  justify-content: space-around;
  background: var(--surface);
  border-top: 1px solid var(--border);
  padding: 8px 0 calc(env(safe-area-inset-bottom) + 8px);
}

nav.tabs a {
  text-decoration: none;
  color: var(--text-2);
  font-size: 0.8rem;
  font-weight: 600;
  padding: 4px 10px;
}

nav.tabs a.router-link-active {
  color: var(--text);
}
```

`src/main.ts`. An installed app on iOS resumes from memory, often hours later, still holding the
data it had. Back after 10 minutes or on a new day, it reloads. The service worker makes the
reload quick, and the data comes fresh.

```ts
import { createApp } from 'vue'
import App from './App.vue'
import { today } from './lib/dates'
import { router } from './router'
import './style.css'

createApp(App).use(router).mount('#app')

// An installed app on iOS resumes where it left off, often hours later, still holding the data it
// loaded then. Back after 10 minutes or on a new day, start again: the service worker makes the
// restart quick, and the data comes fresh.
const openedOn = today()
let hiddenAt = 0
document.addEventListener('visibilitychange', () => {
  if (document.hidden) hiddenAt = Date.now()
  else if (hiddenAt && (Date.now() - hiddenAt > 10 * 60_000 || today() !== openedOn)) location.reload()
})
```

`src/router.ts`. Only Today for now; each later step adds its screen's line.

```ts
import { createRouter, createWebHashHistory } from 'vue-router'
import TodayView from './views/TodayView.vue'

// Hash URLs (#/week) because GitHub Pages can't route every path to index.html.
// Screens other than Today load on first visit, so the charts and the FIT decoder stay off
// the first screen.
export const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', component: TodayView },
  ],
  scrollBehavior: () => ({ top: 0 }),
})
```

`src/App.vue`: the screen, with the tab bar under it.

```vue
<template>
  <main>
    <RouterView />
  </main>
  <nav class="tabs">
    <RouterLink to="/" exact-active-class="router-link-active">Today</RouterLink>
    <RouterLink to="/week">Week</RouterLink>
    <RouterLink to="/trends">Trends</RouterLink>
    <RouterLink to="/race">Race</RouterLink>
    <RouterLink to="/coach">Coach</RouterLink>
  </nav>
</template>
```

`src/lib/useAsync.ts`. A promise as reactive state, re-run when a route parameter changes, so
going from one session to the next reloads the data.

```ts
import { ref, shallowRef, watchEffect } from 'vue'

/**
 * A promise as reactive state for a template. `source` re-runs when anything reactive it reads
 * changes, such as a route parameter, and a late answer for an old parameter is dropped.
 */
export function useAsync<T>(source: () => Promise<T>) {
  const data = shallowRef<T>()
  const error = ref<string>()
  watchEffect((onCleanup) => {
    let stale = false
    onCleanup(() => (stale = true))
    error.value = undefined
    source().then(
      (value) => {
        if (!stale) data.value = value
      },
      (e: unknown) => {
        if (!stale) error.value = e instanceof Error ? e.message : String(e)
      },
    )
  })
  return { data, error }
}
```

Four components. `src/components/StatTile.vue`:

```vue
<script setup lang="ts">
defineProps<{ label: string; value: string; note?: string }>()
</script>

<template>
  <div class="card">
    <div class="muted">{{ label }}</div>
    <div class="tile-value">{{ value }}</div>
    <div v-if="note" class="muted">{{ note }}</div>
  </div>
</template>
```

`src/components/StatusPill.vue`:

```vue
<script setup lang="ts">
import type { Status } from '../lib/week'

defineProps<{ status: Status }>()

// A status colour never stands alone: the pill always says the word too.
const look: Record<Status, [string, string]> = {
  done: ['good', 'Done'],
  missed: ['serious', 'Missed'],
  today: ['', 'Today'],
  upcoming: ['', 'Planned'],
  rest: ['', 'Rest'],
}
</script>

<template>
  <span class="pill" :class="look[status][0]">{{ look[status][1] }}</span>
</template>
```

`src/components/SessionItem.vue`: one planned session, its status, and a link to what was done.

```vue
<script setup lang="ts">
import { computed } from 'vue'
import { hm } from '../lib/format'
import { render } from '../lib/markdown'
import type { Row } from '../lib/week'
import StatusPill from './StatusPill.vue'

const props = defineProps<{ row: Row }>()
const s = computed(() => props.row.session)
const a = computed(() => props.row.activity)
const when = computed(() =>
  [s.value.minutes ? hm(s.value.minutes) : '', { am: 'morning', pm: 'evening', any: '' }[s.value.slot], s.value.key ? 'key session' : '', s.value.optional ? 'optional' : '']
    .filter(Boolean)
    .join(' · '),
)
</script>

<template>
  <div class="card">
    <div class="row">
      <h3>{{ s.title }}</h3>
      <StatusPill :status="row.status" />
    </div>
    <p v-if="when" class="muted">{{ when }}</p>
    <p style="margin: 6px 0 0">{{ s.why }}</p>
    <details v-if="s.details">
      <summary>Details</summary>
      <div class="prose" v-html="render(s.details)" />
    </details>
    <p v-if="a" class="muted">
      <RouterLink :to="`/session/${a.activity_id}`">
        Done: {{ hm(a.duration_min) }}{{ a.distance_km ? ` · ${a.distance_km} km` : '' }}{{ a.avg_hr ? ` · ${a.avg_hr} bpm` : '' }}
      </RouterLink>
    </p>
  </div>
</template>
```

`src/components/GuardrailList.vue`:

```vue
<script setup lang="ts">
import type { Check } from '../lib/guardrails'

// The checks from PLAN.md's Guardrails, fired ones first.
const props = defineProps<{ checks: Check[]; onlyFired?: boolean }>()
const shown = () => [...props.checks].filter((c) => !props.onlyFired || c.fired).sort((a, b) => Number(b.fired) - Number(a.fired))
</script>

<template>
  <div v-for="c in shown()" :key="c.id" class="card">
    <div class="row">
      <h3>{{ c.title }}</h3>
      <span class="pill" :class="c.fired ? 'critical' : 'good'">{{ c.fired ? 'Fired' : 'Clear' }}</span>
    </div>
    <p class="muted">{{ c.detail }}</p>
    <p v-if="c.fired" style="margin: 6px 0 0">{{ c.action }}</p>
  </div>
</template>
```

`src/views/TodayView.vue`.
- Readiness is the one big number on the screen.
- "Not synced yet today" shows until a sync brings today's row. Until then, the tiles say which
  day they're from.
- Tomorrow's sessions come from tomorrow's own week file, because on a Sunday that's next week's.

```vue
<script setup lang="ts">
import { computed } from 'vue'
import GuardrailList from '../components/GuardrailList.vue'
import SessionItem from '../components/SessionItem.vue'
import StatTile from '../components/StatTile.vue'
import { defaultGuardrails, week } from '../data/plan'
import { activities, days } from '../data/tables'
import { addDays, label, mondayOf, today } from '../lib/dates'
import { checks } from '../lib/guardrails'
import { n0, n1 } from '../lib/format'
import { useAsync } from '../lib/useAsync'
import { match } from '../lib/week'

const day = today()
const tomorrow = addDays(day, 1)

const { data, error } = useAsync(async () => {
  const [d, a, thisWeek, nextWeek] = await Promise.all([days(), activities(), week(mondayOf(day)), week(mondayOf(tomorrow))])
  return { days: d, activities: a, thisWeek, nextWeek }
})

const last = computed(() => data.value?.days.at(-1))
const fresh = computed(() => last.value?.date === day) // true once a sync has run today

/** The planned sessions on `date`, from its own week's file: on a Sunday, tomorrow is next week. */
const sessions = (date: string) => {
  if (!data.value) return []
  const w = mondayOf(date) === mondayOf(day) ? data.value.thisWeek : data.value.nextWeek
  return w ? match(w, data.value.activities, day).rows.filter((r) => r.session.date === date) : []
}
const all = computed(() =>
  data.value ? checks(data.value.days, data.value.activities, data.value.thisWeek, data.value.thisWeek?.guardrails ?? defaultGuardrails(), day) : [],
)
const fired = computed(() => all.value.filter((c) => c.fired))
</script>

<template>
  <h1>Today</h1>
  <p class="muted">
    {{ label(day, { weekday: 'long', day: 'numeric', month: 'long' }) }}
    <template v-if="data?.thisWeek"> · {{ data.thisWeek.label }}, {{ data.thisWeek.phase }}</template>
  </p>
  <p v-if="error" class="card">Couldn't load the data: {{ error }}</p>

  <template v-if="data && last">
    <div class="card" style="margin-top: 12px">
      <div class="muted">Readiness on waking</div>
      <template v-if="fresh">
        <div class="hero">{{ n0(last.readiness) }}</div>
        <div class="muted">{{ last.readiness_level?.toLowerCase() }}</div>
      </template>
      <p v-else class="muted">Not synced yet today. The newest day is {{ label(last.date) }}.</p>
    </div>

    <p v-if="!fresh" class="muted">The tiles below are from {{ label(last.date) }}.</p>
    <div class="tiles">
      <StatTile label="Sleep" :value="n1(last.sleep_h, ' h')" :note="`score ${n0(last.sleep_score)}`" />
      <StatTile label="Overnight HRV" :value="n0(last.hrv, ' ms')" :note="`7-day ${n0(last.hrv_7d)} · range ${n0(last.hrv_baseline_low)}–${n0(last.hrv_baseline_high)}`" />
      <StatTile label="Resting HR" :value="n0(last.rhr, ' bpm')" :note="`7-day ${n0(last.rhr_7d)}`" />
      <StatTile label="Training status" :value="last.training_status?.split('_')[0].toLowerCase() ?? '–'" :note="`ACWR ${last.acwr ?? '–'}`" />
    </div>

    <h2>Guardrails</h2>
    <p class="muted">Computed from Garmin's numbers with the thresholds in the week file.</p>
    <GuardrailList v-if="fired.length" :checks="all" only-fired />
    <div v-else class="card"><span class="pill good">All clear</span></div>
    <details>
      <summary>Every check</summary>
      <GuardrailList :checks="all" />
    </details>

    <h2>Today's sessions</h2>
    <p v-if="!data.thisWeek" class="card muted">No week file for this week yet. Claude writes plan/{{ mondayOf(day) }}.json at the review.</p>
    <SessionItem v-for="(row, i) in sessions(day)" :key="i" :row="row" />

    <h2>Tomorrow</h2>
    <SessionItem v-for="(row, i) in sessions(tomorrow)" :key="i" :row="row" />
    <p v-if="!sessions(tomorrow).length" class="muted">Nothing in the plan yet.</p>
  </template>
</template>
```

**Check it:** `npm run build` passes. Then open `npm run dev` at
`http://localhost:5173/training-hub/`. On 2026-11-28 it showed:
- readiness 23, *poor*
- four guardrails fired:
  - 7-day HRV, 42 against a floor of 45, under it 8 days running
  - sustained strain, 8 of 7 days
  - readiness, under 30 on 3 of the last 5 mornings
  - easy running, 67% of run time in Z0–2
- *Run · Easy 30'* done, and *Swim · Benchmark* still to come

From Monday 30 Nov, Today says there's no week file until W5 exists. That is the next step for
the coach, not for the code.

### Step B7 — Week

`src/components/ActivityItem.vue`: a session that was done but not planned.

```vue
<script setup lang="ts">
import type { Activity } from '../data/tables'
import { hm } from '../lib/format'

defineProps<{ activity: Activity }>()
</script>

<template>
  <RouterLink :to="`/session/${activity.activity_id}`" class="card" style="display: block; text-decoration: none">
    <div class="row">
      <h3>{{ activity.name ?? activity.sport }}</h3>
      <span class="muted">{{ activity.start }}</span>
    </div>
    <p class="muted">
      {{ hm(activity.duration_min) }}{{ activity.distance_km ? ` · ${activity.distance_km} km` : '' }}{{ activity.avg_hr ? ` · ${activity.avg_hr} bpm` : '' }}{{ activity.load ? ` · load ${Math.round(activity.load)}` : '' }}
    </p>
  </RouterLink>
</template>
```

`src/views/WeekView.vue`.
- The hours card is a meter list: each sport's done hours against its planned hours.
- A week without a file still shows what was done.

```vue
<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import ActivityItem from '../components/ActivityItem.vue'
import SessionItem from '../components/SessionItem.vue'
import { defaultGuardrails, week } from '../data/plan'
import { activities } from '../data/tables'
import { addDays, label, mondayOf, today, weekDates } from '../lib/dates'
import { hm } from '../lib/format'
import { color } from '../lib/sports'
import { useAsync } from '../lib/useAsync'
import { between, easyRunShare, match, totals } from '../lib/week'

const route = useRoute()
const monday = computed(() => (route.params.monday as string | undefined) ?? mondayOf(today()))
const sunday = computed(() => addDays(monday.value, 6))

const { data, error } = useAsync(async () => {
  const [a, w] = await Promise.all([activities(), week(monday.value)])
  return { activities: a, week: w }
})

const matched = computed(() => (data.value?.week ? match(data.value.week, data.value.activities, today()) : null))
const done = computed(() => (data.value ? between(data.value.activities, monday.value, sunday.value) : []))
const byDiscipline = computed(() => (data.value ? totals(data.value.week, data.value.activities, monday.value) : []))
const planned = computed(() => byDiscipline.value.reduce((sum, t) => sum + t.planned, 0))
const actual = computed(() => byDiscipline.value.reduce((sum, t) => sum + t.done, 0))
const easy = computed(() => easyRunShare(done.value))
const target = computed(() => (data.value?.week?.guardrails ?? defaultGuardrails()).easy_run_share)

/** What to list under a day: planned sessions with their status, then anything unplanned. */
const dayRows = (date: string) => matched.value?.rows.filter((r) => r.session.date === date) ?? []
const dayExtras = (date: string) =>
  (matched.value ? matched.value.extras : done.value.filter((a) => a.duration_min >= 10)).filter((a) => a.date === date)
const meter = (value: number, of: number) => `${Math.min(100, of ? (value / of) * 100 : 0)}%`
</script>

<template>
  <div class="row">
    <RouterLink :to="`/week/${addDays(monday, -7)}`" class="muted">← Prev</RouterLink>
    <RouterLink :to="`/week/${addDays(monday, 7)}`" class="muted">Next →</RouterLink>
  </div>
  <h1>{{ data?.week ? `${data.week.label} · ${data.week.phase}` : 'Week' }}</h1>
  <p class="muted">{{ label(monday) }} – {{ label(sunday) }}</p>
  <p v-if="data?.week?.focus">{{ data.week.focus }}</p>
  <p v-if="error" class="card">Couldn't load the data: {{ error }}</p>

  <template v-if="data">
    <div class="card">
      <div class="row">
        <h3>Hours</h3>
        <span>
          {{ hm(actual) }} done<template v-if="planned"> of {{ hm(planned) }} planned</template>
          <template v-if="data.week?.hours"> · target {{ data.week.hours.low }}–{{ data.week.hours.high }} h</template>
        </span>
      </div>
      <template v-for="t in byDiscipline" :key="t.discipline">
        <div v-if="t.planned || t.done" class="row muted" style="margin-top: 6px">
          <span><span class="swatch" :style="{ background: color(t.discipline) }" />{{ t.label }}</span>
          <span>{{ hm(t.done) }}<template v-if="t.planned"> / {{ hm(t.planned) }}</template></span>
        </div>
        <div v-if="t.planned" class="meter">
          <div :style="{ width: meter(t.done, t.planned), background: color(t.discipline) }" />
        </div>
      </template>
    </div>

    <div v-if="easy" class="card">
      <div class="row">
        <h3>Easy running</h3>
        <span>{{ Math.round(easy.share * 100) }}% in Z0–2</span>
      </div>
      <p class="muted">Of {{ hm(easy.minutes) }} run time; at least {{ target * 100 }}% (computed)</p>
      <div class="meter"><div :style="{ width: meter(easy.share, 1), background: 'var(--series-3)' }" /></div>
    </div>

    <p v-if="!data.week" class="card muted">No week file for this week. Showing what was done.</p>

    <template v-for="date in weekDates(monday)" :key="date">
      <h2>{{ label(date) }}<span v-if="date === today()" class="pill" style="margin-left: 8px">Today</span></h2>
      <SessionItem v-for="(row, i) in dayRows(date)" :key="i" :row="row" />
      <ActivityItem v-for="a in dayExtras(date)" :key="a.activity_id" :activity="a" />
      <p v-if="!dayRows(date).length && !dayExtras(date).length" class="muted">Nothing.</p>
    </template>
  </template>
</template>
```

Add its route to `src/router.ts`, under Today's:

```ts
    { path: '/week/:monday?', component: () => import('./views/WeekView.vue') },
```

**Check it:** open `#/week/2026-11-23`. On 2026-11-28 it showed:
- 6:52 done of 7:55 planned
- *Strength · Upper A light* missed
- *Swim · Benchmark* today
- Sunday's two sessions planned
- every other session done, each linking to its Session screen

### Step B8 — Charts, and Session

`src/lib/charts.ts`: the chrome every chart shares, and the hover layer. The hover layer is a
crosshair that snaps to the nearest point, a marker, and a tooltip.

```ts
import * as Plot from '@observablehq/plot'

// Shared chart chrome: a transparent background, axes in the secondary ink, hairline gridlines,
// 2px lines. Every chart sits in a ChartCard, which also gives it a table view.

export const frame = (width: number, height = 150): Plot.PlotOptions => ({
  width,
  height,
  marginLeft: 36,
  marginRight: 12,
  marginTop: 12,
  marginBottom: 24,
  style: { background: 'transparent', color: 'var(--text-2)', fontSize: '11px', fontFamily: 'inherit' },
  x: { label: null },
  y: { label: null, nice: true },
})

export const grid = () => Plot.gridY({ stroke: 'var(--grid)', strokeOpacity: 1 })

/** A 2px line in one colour. */
export const line = <T>(data: T[], x: (d: T) => unknown, y: (d: T) => unknown, stroke = 'var(--series-1)') =>
  Plot.lineY(data, { x, y, stroke, strokeWidth: 2, curve: 'monotone-x' })

/** The hover layer for a line: a crosshair that snaps to the nearest x, a marker, and a tooltip. */
export function hover<T>(data: T[], x: (d: T) => unknown, y: (d: T) => unknown, title: (d: T) => string, fill = 'var(--series-1)') {
  return [
    Plot.ruleX(data, Plot.pointerX({ x, stroke: 'var(--axis)' })),
    Plot.dot(data, Plot.pointerX({ x, y, r: 4, fill, stroke: 'var(--surface)', strokeWidth: 2 })),
    Plot.tip(data, Plot.pointerX({ x, y, title, fill: 'var(--surface)', stroke: 'var(--axis)' })),
  ]
}
```

`src/components/PlotChart.vue`: Plot draws plain SVG at a given width. This redraws it whenever
the card's width changes, such as when the phone rotates.

```vue
<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

// Draws what `render` returns at the container's width, and again whenever the width changes.
const props = defineProps<{ render: (width: number) => Element }>()

const el = ref<HTMLDivElement>()
let width = 0

const draw = () => {
  if (el.value && width > 0) el.value.replaceChildren(props.render(width))
}

const observer = new ResizeObserver(([entry]) => {
  const next = Math.floor(entry.contentRect.width)
  if (next !== width) {
    width = next
    draw()
  }
})

onMounted(() => observer.observe(el.value!))
onBeforeUnmount(() => observer.disconnect())
watch(() => props.render, draw)
</script>

<template>
  <div ref="el" class="plot" />
</template>
```

`src/components/ChartCard.vue`: a chart's title, with a table view under it, so no value is
reachable only by hovering.

```vue
<script setup lang="ts" generic="Row">
// A chart with its title and its table view: every value stays readable without hovering.
defineProps<{
  title: string
  note?: string
  rows: Row[]
  columns: { label: string; value: (row: Row) => string }[]
}>()
</script>

<template>
  <figure class="card" style="margin-inline: 0">
    <h3>{{ title }}</h3>
    <p v-if="note" class="muted">{{ note }}</p>
    <slot />
    <details>
      <summary>Table</summary>
      <div class="scroll">
        <table>
          <thead>
            <tr>
              <th v-for="c in columns" :key="c.label">{{ c.label }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(row, i) in rows" :key="i">
              <td v-for="c in columns" :key="c.label">{{ c.value(row) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </details>
  </figure>
</template>
```

`src/components/ZoneBar.vue`. Time in Garmin's HR zones as one bar split into parts. Shares are
printed only on parts wide enough to hold them, and the legend gives every zone's minutes.

```vue
<script setup lang="ts">
import { computed } from 'vue'
import type { Activity } from '../data/tables'
import { n1 } from '../lib/format'

// Time in Garmin's HR zones as one whole split into parts. Z0 is the time below zone 1.
const props = defineProps<{ activity: Activity }>()

const zones = computed(() => {
  const a = props.activity
  const minutes = [a.z0_min, a.z1_min, a.z2_min, a.z3_min, a.z4_min, a.z5_min].map((m) => m ?? 0)
  const total = minutes.reduce((sum, m) => sum + m, 0)
  return minutes.map((min, i) => ({ name: `Z${i}`, min, share: total ? min / total : 0, i }))
})
</script>

<template>
  <div class="zonebar" role="img" :aria-label="zones.map((z) => `${z.name} ${n1(z.min)} min`).join(', ')">
    <template v-for="z in zones" :key="z.name">
      <div v-if="z.min > 0" :style="{ flexGrow: z.min, background: `var(--zone-${z.i})`, color: `var(--zone-ink-${z.i})` }" :title="`${z.name}: ${n1(z.min)} min`">
        <span v-if="z.share >= 0.12">{{ Math.round(z.share * 100) }}%</span>
      </div>
    </template>
  </div>
  <div class="muted legend">
    <span v-for="z in zones" :key="z.name"><span class="swatch" :style="{ background: `var(--zone-${z.i})` }" />{{ z.name }} {{ n1(z.min) }} min</span>
  </div>
</template>

<style scoped>
.zonebar {
  display: flex;
  gap: 2px;
  height: 28px;
  margin: 8px 0 4px;
}
.legend {
  display: flex;
  flex-wrap: wrap;
  gap: 2px 12px;
}
.zonebar > div {
  min-width: 2px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  padding-left: 6px;
  font-size: 0.75rem;
  font-weight: 600;
  overflow: hidden;
}
</style>
```

`src/views/SessionView.vue`.
- One small chart per measure, all on the same time axis: never two y-scales on one chart.
- Water stops would stretch a pace axis to 15:00 /km, so pace frames the middle 96% and clips
  the rest.

```vue
<script setup lang="ts">
import * as Plot from '@observablehq/plot'
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import ChartCard from '../components/ChartCard.vue'
import PlotChart from '../components/PlotChart.vue'
import StatTile from '../components/StatTile.vue'
import ZoneBar from '../components/ZoneBar.vue'
import { bucket, fit, type Point } from '../data/fit'
import { week } from '../data/plan'
import { activities } from '../data/tables'
import { frame, grid, hover, line } from '../lib/charts'
import { label, mondayOf, today } from '../lib/dates'
import { feelWord, hm, mss, n0, n1, speed } from '../lib/format'
import { render } from '../lib/markdown'
import { discipline } from '../lib/sports'
import { useAsync } from '../lib/useAsync'
import { match } from '../lib/week'

const route = useRoute()

const { data, error } = useAsync(async () => {
  const id = route.params.id as string
  const all = await activities()
  const activity = all.find((a) => a.activity_id === id)
  if (!activity) throw new Error(`No session ${id} in the tables`)
  const [file, plan] = await Promise.all([activity.fit ? fit(activity.fit) : null, week(mondayOf(activity.date))])
  const planned = plan ? match(plan, all, today()).rows.find((r) => r.activity === activity)?.session : undefined
  return { activity, file, planned }
})

const a = computed(() => data.value?.activity)
const kind = computed(() => (a.value ? discipline(a.value.sport) : 'other'))
const points = computed(() => (data.value?.file ? bucket(data.value.file.samples, 10) : []))
const minutes = computed(() => (data.value?.file ? bucket(data.value.file.samples, 60) : [])) // the table view

/** One small chart per measure, all on the same time axis: never two scales on one chart. */
interface Measure {
  title: string
  value: (p: Point) => number | null
  text: (v: number) => string
  reverse?: boolean
}
const measures = computed((): Measure[] => {
  const list: Measure[] = [{ title: 'Heart rate', value: (p) => p.hr, text: (v) => `${Math.round(v)} bpm` }]
  if (kind.value === 'run') {
    list.push({ title: 'Pace', value: (p) => (p.kmh && p.kmh > 3 ? 60 / p.kmh : null), text: (v) => `${mss(v)} /km`, reverse: true })
  } else if (kind.value === 'bike') {
    list.push({ title: 'Speed', value: (p) => p.kmh, text: (v) => `${v.toFixed(1)} km/h` })
  }
  list.push({ title: 'Power', value: (p) => p.watts, text: (v) => `${Math.round(v)} W` })
  return list.filter((m) => points.value.some((p) => m.value(p) != null))
})

const chart = (m: Measure) => (width: number) => {
  const series = points.value.flatMap((p) => {
    const y = m.value(p)
    return y == null ? [] : [{ min: p.min, y }]
  })
  // Water stops and walk breaks would stretch a pace axis to 15:00/km: frame the middle 96% and clip.
  const ys = series.map((d) => d.y).sort((p, q) => p - q)
  const domain = m.reverse && ys.length > 50 ? [ys[Math.floor(ys.length * 0.02)], ys[Math.floor(ys.length * 0.98)]] : undefined
  return Plot.plot({
    ...frame(width, 130),
    clip: domain !== undefined,
    x: { label: null, tickFormat: (v: number) => hm(v) },
    y: { label: null, nice: true, reverse: m.reverse, domain, tickFormat: m.reverse ? (v: number) => mss(v) : undefined },
    marks: [grid(), line(series, (d) => d.min, (d) => d.y), ...hover(series, (d) => d.min, (d) => d.y, (d) => `${m.text(d.y)}  ·  ${hm(d.min)}`)],
  })
}
</script>

<template>
  <p v-if="error" class="card">{{ error }}</p>
  <template v-if="a">
    <RouterLink :to="`/week/${mondayOf(a.date)}`" class="muted">← {{ label(a.date) }}</RouterLink>
    <h1>{{ a.name ?? a.sport }}</h1>
    <p class="muted">{{ label(a.date, { weekday: 'long', day: 'numeric', month: 'long' }) }} at {{ a.start }} · {{ a.sport.replaceAll('_', ' ') }}</p>

    <div class="tiles" style="margin-top: 12px">
      <StatTile label="Time" :value="hm(a.duration_min)" :note="a.distance_km ? `${a.distance_km} km` : undefined" />
      <StatTile v-if="a.speed_kmh" label="Pace" :value="speed(kind, a.speed_kmh)" :note="a.cadence ? `cadence ${a.cadence}` : undefined" />
      <StatTile label="Heart rate" :value="n0(a.avg_hr, ' bpm')" :note="`max ${n0(a.max_hr)}`" />
      <StatTile label="Load" :value="n0(a.load)" :note="`TE ${n1(a.te_aerobic)} aerobic · ${n1(a.te_anaerobic)} anaerobic`" />
      <StatTile v-if="a.avg_power" label="Power" :value="n0(a.avg_power, ' W')" :note="`normalized ${n0(a.norm_power)} W`" />
      <StatTile v-if="a.weather_feels_c != null" label="Feels like" :value="n0(a.weather_feels_c, ' °C')" />
      <StatTile v-if="a.rpe != null" label="RPE" :value="`${a.rpe / 10}/10`" :note="a.feel != null ? `felt ${feelWord(a.feel)}` : undefined" />
    </div>

    <div class="card">
      <h3>Time in HR zones</h3>
      <ZoneBar :activity="a" />
    </div>

    <div v-if="data?.planned" class="card">
      <div class="muted">Planned</div>
      <h3>{{ data.planned.title }}</h3>
      <p style="margin: 6px 0 0">{{ data.planned.why }}</p>
      <div v-if="data.planned.details" class="prose" v-html="render(data.planned.details)" />
    </div>

    <ChartCard
      v-for="m in measures"
      :key="m.title"
      :title="m.title"
      :rows="minutes.filter((p) => m.value(p) != null)"
      :columns="[
        { label: 'Minute', value: (p) => hm(p.min) },
        { label: m.title, value: (p) => m.text(m.value(p)!) },
      ]"
    >
      <PlotChart :render="chart(m)" />
    </ChartCard>

    <div v-if="data?.file?.laps.length" class="card">
      <h3>Laps</h3>
      <div class="scroll">
        <table>
          <thead>
            <tr><th>#</th><th>Time</th><th>km</th><th>Pace</th><th>HR</th><th>W</th></tr>
          </thead>
          <tbody>
            <tr v-for="(lap, i) in data.file.laps" :key="i">
              <td>{{ i + 1 }}</td>
              <td>{{ mss(lap.min) }}</td>
              <td>{{ lap.km == null ? '–' : lap.km.toFixed(2) }}</td>
              <td>{{ speed(kind, lap.kmh) }}</td>
              <td>{{ n0(lap.hr) }}</td>
              <td>{{ n0(lap.watts) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </template>
</template>
```

Add its route:

```ts
    { path: '/session/:id', component: () => import('./views/SessionView.vue') },
```

**Check it:** open `#/session/25157073845`, the Galaxy Run:
- 2:08 and 6:07 /km
- zones: 21% Z3 and 77% Z4
- laps: 6:14, 6:20 and 6:34 first, and 5:31, 5:32 and 5:05 last, matching `ATHLETE.md`

A session on a day with a week file also shows the planned session it matched. Thursday's
*Strength · Legs light* is one.

### Step B9 — Trends

One range control for every chart, so the numbers on the screen always agree.
- **Hours per week:** colour follows the sport, never its rank.
- **Aerobic trend:** this one needs the stream of every long run. The first time, a button reads
  those FIT files; each result is kept in `localStorage` under its file name, and after that the
  chart draws at once.

`src/views/TrendsView.vue`:

```vue
<script setup lang="ts">
import * as Plot from '@observablehq/plot'
import { computed, ref, watchEffect } from 'vue'
import ChartCard from '../components/ChartCard.vue'
import PlotChart from '../components/PlotChart.vue'
import { fit, speedAtHr } from '../data/fit'
import { activities, days } from '../data/tables'
import { addDays, asDate, label, mondayOf, today } from '../lib/dates'
import { frame, grid, hover, line } from '../lib/charts'
import { clockMinutes, hm, mss, n0, n1 } from '../lib/format'
import { color, discipline, DISCIPLINES } from '../lib/sports'
import { useAsync } from '../lib/useAsync'

const { data, error } = useAsync(async () => ({ days: await days(), activities: await activities() }))

// One range for every chart on the screen, so the numbers always agree.
const ranges = [
  { key: 28, label: '4 weeks' },
  { key: 84, label: '12 weeks' },
  { key: 0, label: 'All' },
]
const range = ref(84)
const from = computed(() => (range.value ? addDays(today(), -range.value + 1) : '0000'))
const shownDays = computed(() => data.value?.days.filter((d) => d.date >= from.value) ?? [])
const shownActivities = computed(() => data.value?.activities.filter((a) => a.date >= from.value) ?? [])

/** One day-by-day series: the date and one value, blanks dropped. */
const daily = (value: (d: (typeof shownDays.value)[number]) => number | null) =>
  shownDays.value.flatMap((d) => {
    const y = value(d)
    return y == null ? [] : [{ day: d.date, date: asDate(d.date), y }]
  })

type Series = ReturnType<typeof daily>
const lineChart = (series: Series, text: (y: number) => string, extra: Plot.Markish[] = [], tickFormat?: (y: number) => string) => (width: number) =>
  Plot.plot({
    ...frame(width),
    y: { label: null, nice: true, tickFormat },
    marks: [grid(), ...extra, line(series, (d) => d.date, (d) => d.y), ...hover(series, (d) => d.date, (d) => d.y, (d) => `${text(d.y)}  ·  ${label(d.day)}`)],
  })

// HRV: the 7-day average against Garmin's balanced range, with each night as a grey dot.
const hrv = computed(() =>
  shownDays.value.flatMap((d) => (d.hrv_7d == null ? [] : [{ day: d.date, date: asDate(d.date), y: d.hrv_7d, night: d.hrv, low: d.hrv_baseline_low, high: d.hrv_baseline_high }])),
)
const hrvChart = (width: number) =>
  Plot.plot({
    ...frame(width),
    marks: [
      Plot.areaY(hrv.value, { x: (d) => d.date, y1: (d) => d.low, y2: (d) => d.high, fill: 'var(--series-1)', fillOpacity: 0.1, curve: 'step' }),
      grid(),
      Plot.dot(hrv.value, { x: (d) => d.date, y: (d) => d.night, r: 2, fill: 'var(--axis)' }),
      line(hrv.value, (d) => d.date, (d) => d.y),
      ...hover(hrv.value, (d) => d.date, (d) => d.y, (d) => `${d.y} ms 7-day  ·  ${d.night ?? '–'} that night  ·  range ${d.low}–${d.high}  ·  ${label(d.day)}`),
    ],
  })

const readiness = computed(() => daily((d) => d.readiness))
const sleep = computed(() => daily((d) => d.sleep_h))
const rhr = computed(() => daily((d) => d.rhr))
const halfMarathon = computed(() => daily((d) => clockMinutes(d.pred_hm)))
const vo2 = computed(() => [
  ...daily((d) => d.vo2max_run).map((p) => ({ ...p, kind: 'Run' })),
  ...daily((d) => d.vo2max_bike).map((p) => ({ ...p, kind: 'Bike' })),
])
const vo2Chart = (width: number) =>
  Plot.plot({
    ...frame(width),
    marks: [
      grid(),
      line(vo2.value.filter((p) => p.kind === 'Run'), (d) => d.date, (d) => d.y, color('run')),
      line(vo2.value.filter((p) => p.kind === 'Bike'), (d) => d.date, (d) => d.y, color('bike')),
      Plot.tip(vo2.value, Plot.pointer({ x: (d) => d.date, y: (d) => d.y, title: (d) => `${d.y.toFixed(1)} ${d.kind}  ·  ${label(d.day)}`, fill: 'var(--surface)', stroke: 'var(--axis)' })),
    ],
  })

// Sleep, one column per night, with the short-night line.
const sleepChart = (width: number) =>
  Plot.plot({
    ...frame(width),
    marks: [
      grid(),
      Plot.rectY(sleep.value, { x: (d) => d.date, y: (d) => d.y, interval: 'day', fill: 'var(--series-1)', inset: 0.5, ry2: 2, title: (d) => `${d.y.toFixed(1)} h  ·  ${label(d.day)}`, tip: { fill: 'var(--surface)', stroke: 'var(--axis)' } }),
      Plot.ruleY([5], { stroke: 'var(--text-2)' }),
    ],
  })

// Hours per week by discipline, stacked; colour follows the discipline, never its rank.
const weekly = computed(() => {
  const sums = new Map<string, number>()
  for (const a of shownActivities.value) {
    const key = `${mondayOf(a.date)}|${discipline(a.sport)}`
    sums.set(key, (sums.get(key) ?? 0) + a.duration_min)
  }
  return [...sums].map(([key, minutes]) => {
    const [monday, d] = key.split('|')
    return { monday, date: asDate(monday), label: DISCIPLINES.find((x) => x.key === d)!.label, hours: minutes / 60 }
  })
})
const weeklyChart = (width: number) =>
  Plot.plot({
    ...frame(width, 180),
    color: { domain: DISCIPLINES.map((d) => d.label), range: DISCIPLINES.map((d) => color(d.key)), legend: true },
    marks: [
      grid(),
      Plot.rectY(weekly.value, {
        x: (d) => d.date,
        y: (d) => d.hours,
        fill: (d) => d.label,
        interval: 'monday',
        order: DISCIPLINES.map((d) => d.label),
        insetLeft: 2,
        insetRight: 2,
        insetTop: 1,
        insetBottom: 1, // a 2px gap between stacked segments
        title: (d) => `${hm(d.hours * 60)} ${d.label}  ·  week of ${label(d.monday)}`,
        tip: { fill: 'var(--surface)', stroke: 'var(--axis)' },
      }),
    ],
  })

// PLAN.md's aerobic trend: pace at HR 150-155 over the first 30 min of each outdoor run of 60+ min.
// Each FIT file is fetched and decoded once; the result is kept in localStorage under its file name.
const KEY = 'speed-at-hr-150-155:'
const longRuns = computed(() => shownActivities.value.filter((a) => a.sport === 'running' && a.duration_min >= 60 && a.fit))
const missing = computed(() => longRuns.value.filter((a) => localStorage.getItem(KEY + a.fit) === null).length)
const aerobic = ref<{ day: string; date: Date; y: number; feels: number | null }[]>([])
const busy = ref(false)

async function computeAerobic() {
  busy.value = true
  const out: typeof aerobic.value = []
  for (const a of longRuns.value) {
    let kmh = JSON.parse(localStorage.getItem(KEY + a.fit) ?? 'null') as number | null
    if (localStorage.getItem(KEY + a.fit) === null) {
      kmh = speedAtHr((await fit(a.fit!)).samples)
      localStorage.setItem(KEY + a.fit, JSON.stringify(kmh))
    }
    if (kmh) out.push({ day: a.date, date: asDate(a.date), y: 60 / kmh, feels: a.weather_feels_c })
  }
  aerobic.value = out
  busy.value = false
}
watchEffect(() => {
  if (data.value && missing.value === 0 && !busy.value) computeAerobic() // everything is cached: no downloads
})
const aerobicChart = (width: number) =>
  Plot.plot({
    ...frame(width),
    y: { label: null, nice: true, reverse: true, tickFormat: (v: number) => mss(v) },
    marks: [
      grid(),
      line(aerobic.value, (d) => d.date, (d) => d.y),
      Plot.dot(aerobic.value, { x: (d) => d.date, y: (d) => d.y, r: 4, fill: 'var(--series-1)', stroke: 'var(--surface)', strokeWidth: 2 }),
      ...hover(aerobic.value, (d) => d.date, (d) => d.y, (d) => `${mss(d.y)} /km  ·  feels ${n0(d.feels)} °C  ·  ${label(d.day)}`),
    ],
  })

const dayColumns = (name: string, text: (y: number) => string) => [
  { label: 'Day', value: (d: { day: string }) => label(d.day) },
  { label: name, value: (d: { y: number }) => text(d.y) },
]
</script>

<template>
  <h1>Trends</h1>
  <p v-if="error" class="card">Couldn't load the data: {{ error }}</p>
  <div class="segmented" style="margin-top: 12px">
    <button v-for="r in ranges" :key="r.key" :class="{ on: range === r.key }" @click="range = r.key">{{ r.label }}</button>
  </div>

  <template v-if="data">
    <ChartCard title="HRV" note="7-day average in ms; the band is Garmin's balanced range, the dots single nights." :rows="hrv" :columns="dayColumns('7-day', (y) => `${y} ms`)">
      <PlotChart :render="hrvChart" />
    </ChartCard>
    <ChartCard title="Readiness on waking" note="The line at 30 is the guardrail floor." :rows="readiness" :columns="dayColumns('Readiness', (y) => `${y}`)">
      <PlotChart :render="lineChart(readiness, (y) => `${y}`, [Plot.ruleY([30], { stroke: 'var(--text-2)' })])" />
    </ChartCard>
    <ChartCard title="Sleep" note="Hours per night; the line at 5 h is a short night." :rows="sleep" :columns="dayColumns('Sleep', (y) => `${y.toFixed(1)} h`)">
      <PlotChart :render="sleepChart" />
    </ChartCard>
    <ChartCard title="Resting heart rate" note="Beats per minute." :rows="rhr" :columns="dayColumns('Resting HR', (y) => `${y} bpm`)">
      <PlotChart :render="lineChart(rhr, (y) => `${y} bpm`)" />
    </ChartCard>
    <ChartCard title="Hours per week" :rows="weekly" :columns="[
      { label: 'Week of', value: (d) => label(d.monday) },
      { label: 'Discipline', value: (d) => d.label },
      { label: 'Hours', value: (d) => hm(d.hours * 60) },
    ]">
      <PlotChart :render="weeklyChart" />
    </ChartCard>
    <ChartCard title="VO2max" :rows="vo2" :columns="[
      { label: 'Day', value: (d) => label(d.day) },
      { label: 'Sport', value: (d) => d.kind },
      { label: 'VO2max', value: (d) => n1(d.y) },
    ]">
      <p class="muted">
        <span class="swatch" :style="{ background: color('run') }" />Run
        <span class="swatch" :style="{ background: color('bike'), marginLeft: '10px' }" />Bike
      </p>
      <PlotChart :render="vo2Chart" />
    </ChartCard>
    <ChartCard title="Half marathon prediction" note="Garmin's estimate, h:mm." :rows="halfMarathon" :columns="dayColumns('Prediction', (y) => hm(y))">
      <PlotChart :render="lineChart(halfMarathon, (y) => hm(y), [], (y) => hm(y))" />
    </ChartCard>
    <ChartCard title="Aerobic trend" note="Pace at HR 150–155 in the first 30 min of each outdoor run of an hour or more (computed). Read it against feels-like." :rows="aerobic" :columns="[
      { label: 'Day', value: (d) => label(d.day) },
      { label: 'Pace', value: (d) => `${mss(d.y)} /km` },
      { label: 'Feels like', value: (d) => n0(d.feels, ' °C') },
    ]">
      <button v-if="missing && !busy" class="pill" @click="computeAerobic">Compute: reads {{ missing }} FIT files once</button>
      <p v-if="busy" class="muted">Reading FIT files…</p>
      <PlotChart v-if="aerobic.length" :render="aerobicChart" />
    </ChartCard>
  </template>
</template>
```

Add its route:

```ts
    { path: '/trends', component: () => import('./views/TrendsView.vue') },
```

**Check it:** open `#/trends`. Eight charts on the 12-week range. On 2026-11-28 the aerobic
trend's button read *Compute: reads 12 FIT files once*. Afterwards, the 27 Sep 18 km run sits at
7:26 /km.

### Step B10 — Race and Coach

`src/views/RaceView.vue`: the days to go, and the **Targets** and **The season** sections of
`PLAN.md`.

```vue
<script setup lang="ts">
import { computed } from 'vue'
import { RACE } from '../config'
import { markdown } from '../data/docs'
import { week } from '../data/plan'
import { daysBetween, label, mondayOf, today } from '../lib/dates'
import { render, section } from '../lib/markdown'
import { useAsync } from '../lib/useAsync'

const { data, error } = useAsync(async () => {
  const [plan, current] = await Promise.all([markdown('PLAN.md'), week(mondayOf(today()))])
  return { targets: section(plan, 'Targets'), season: section(plan, 'The season'), current }
})
const left = computed(() => daysBetween(today(), RACE.date))
</script>

<template>
  <h1>{{ RACE.name }}</h1>
  <p class="muted">{{ label(RACE.date, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }) }}</p>
  <div class="card" style="margin-top: 12px">
    <div class="hero">{{ left }}</div>
    <div class="muted">days to go, {{ Math.floor(left / 7) }} weeks<template v-if="data?.current"> · now {{ data.current.label }}, {{ data.current.phase }}</template></div>
  </div>
  <p v-if="error" class="card">Couldn't load PLAN.md: {{ error }}</p>
  <div v-if="data?.targets" class="card prose" v-html="render(data.targets)" />
  <div v-if="data?.season" class="card prose" v-html="render(data.season)" />
</template>
```

`src/views/CoachView.vue`: `LOG.md` as entries with the newest open, then `PLAN.md` and
`ATHLETE.md`.

```vue
<script setup lang="ts">
import { ref } from 'vue'
import { markdown } from '../data/docs'
import { entries, render } from '../lib/markdown'
import { useAsync } from '../lib/useAsync'

// What Claude and you wrote: the review log, the plan, the athlete profile.
const tab = ref<'log' | 'plan' | 'athlete'>('log')
const { data, error } = useAsync(async () => {
  const [log, plan, athlete] = await Promise.all([markdown('LOG.md'), markdown('PLAN.md'), markdown('ATHLETE.md')])
  return { log: entries(log), plan, athlete }
})
</script>

<template>
  <h1>Coach</h1>
  <div class="segmented" style="margin-top: 12px">
    <button :class="{ on: tab === 'log' }" @click="tab = 'log'">Log</button>
    <button :class="{ on: tab === 'plan' }" @click="tab = 'plan'">Plan</button>
    <button :class="{ on: tab === 'athlete' }" @click="tab = 'athlete'">Athlete</button>
  </div>
  <p v-if="error" class="card">Couldn't load the documents: {{ error }}</p>
  <template v-if="data">
    <template v-if="tab === 'log'">
      <details v-for="(entry, i) in data.log" :key="entry.title" class="card" :open="i === 0">
        <summary style="color: var(--text); font-weight: 600">{{ entry.title }}</summary>
        <div class="prose" v-html="render(entry.body)" />
      </details>
    </template>
    <div v-else class="card prose" v-html="render(tab === 'plan' ? data.plan : data.athlete)" />
  </template>
</template>
```

`src/router.ts` is now complete:

```ts
import { createRouter, createWebHashHistory } from 'vue-router'
import TodayView from './views/TodayView.vue'

// Hash URLs (#/week) because GitHub Pages can't route every path to index.html.
// Screens other than Today load on first visit, so the charts and the FIT decoder stay off
// the first screen.
export const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', component: TodayView },
    { path: '/week/:monday?', component: () => import('./views/WeekView.vue') },
    { path: '/session/:id', component: () => import('./views/SessionView.vue') },
    { path: '/trends', component: () => import('./views/TrendsView.vue') },
    { path: '/race', component: () => import('./views/RaceView.vue') },
    { path: '/coach', component: () => import('./views/CoachView.vue') },
  ],
  scrollBehavior: () => ({ top: 0 }),
})
```

**Check it:** `#/race` showed *162 days to go, 23 weeks* on 2026-11-28. `#/coach` opens on the
24 Nov entry.

### Step B11 — Make it an app (PWA)

The service worker caches the app's files and the data, network-first, so it opens offline and
fresh when online. The icon is three stripes in the swim, bike and run colours. Every size iOS
and Android want is generated from it at build time.

`public/icon.svg`:

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <rect width="512" height="512" rx="96" fill="#191919"/>
  <rect x="112" y="152" width="288" height="40" rx="20" fill="#338ced"/>
  <rect x="112" y="236" width="288" height="40" rx="20" fill="#e76624"/>
  <rect x="112" y="320" width="288" height="40" rx="20" fill="#00a888"/>
</svg>
```

`pwa-assets.config.ts`:

```ts
import { defineConfig, minimal2023Preset } from '@vite-pwa/assets-generator/config'

// Every icon size iOS and Android want, generated from one SVG at build time.
export default defineConfig({ preset: minimal2023Preset, images: ['public/icon.svg'] })
```

`vite.config.ts`, the whole file again. It is B2's, plus the import and the `VitePWA` block.

```ts
import vue from '@vitejs/plugin-vue'
import { createReadStream, existsSync, statSync } from 'node:fs'
import { extname, join, resolve, sep } from 'node:path'
import type { Connect } from 'vite'
import { defineConfig } from 'vite'
import { VitePWA } from 'vite-plugin-pwa'

// The app lives at <you>.github.io/training-hub/ and reads <you>.github.io/training-data/.
// Locally, this middleware serves the sibling clone at the same path: same code, no CORS,
// and a week file Claude just wrote shows up before it is synced.
const DATA_DIR = resolve(process.env.TRAINING_DATA_DIR ?? '../training-data')
const TYPES: Record<string, string> = {
  '.csv': 'text/csv; charset=utf-8',
  '.json': 'application/json',
  '.md': 'text/markdown; charset=utf-8',
}

const serveData: Connect.NextHandleFunction = (req, res) => {
  const path = join(DATA_DIR, decodeURIComponent((req.url ?? '/').split('?')[0]))
  if (!path.startsWith(DATA_DIR + sep) || !existsSync(path) || !statSync(path).isFile()) {
    res.statusCode = 404 // like Pages: a week with no file is a 404, never index.html
    res.end()
    return
  }
  res.setHeader('Content-Type', TYPES[extname(path)] ?? 'application/octet-stream')
  createReadStream(path).pipe(res)
}

export default defineConfig({
  base: '/training-hub/',
  build: { chunkSizeWarningLimit: 1000 }, // the chart chunk is ~700 kB and loads only with Trends and Session
  plugins: [
    vue(),
    {
      name: 'training-data',
      configureServer: (server) => void server.middlewares.use('/training-data', serveData),
      configurePreviewServer: (server) => void server.middlewares.use('/training-data', serveData),
    },
    VitePWA({
      registerType: 'autoUpdate', // a new deploy takes over on the next launch
      pwaAssets: { config: true, injectThemeColor: false }, // icons from pwa-assets.config.ts; index.html sets the theme colour per mode
      manifest: {
        name: 'Training Hub',
        short_name: 'Training',
        description: 'Plan, recovery and sessions, from training-data.',
        theme_color: '#191919',
        background_color: '#0b0b0b',
        display: 'standalone',
      },
      workbox: {
        runtimeCaching: [
          {
            // A FIT file never changes once synced: keep it.
            urlPattern: ({ url }) => url.pathname.startsWith('/training-data/') && url.pathname.endsWith('.fit'),
            handler: 'CacheFirst',
            options: { cacheName: 'fit', expiration: { maxEntries: 300 } },
          },
          {
            // Tables, week files, Markdown: fresh when online, the last copy when not.
            urlPattern: ({ url }) => url.pathname.startsWith('/training-data/'),
            handler: 'NetworkFirst',
            options: { cacheName: 'data', networkTimeoutSeconds: 4 },
          },
        ],
      },
    }),
  ],
})
```

`index.html`: a theme colour per mode, for the status bar.

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
    <meta name="theme-color" content="#f9f9f9" media="(prefers-color-scheme: light)" />
    <meta name="theme-color" content="#0b0b0b" media="(prefers-color-scheme: dark)" />
    <title>Training Hub</title>
  </head>
  <body>
    <div id="app"></div>
    <script type="module" src="/src/main.ts"></script>
  </body>
</html>
```

`tsconfig.node.json`. The `include` line gains the two config files, so they're type-checked
too:

```json
{
  "compilerOptions": {
    "tsBuildInfoFile": "./node_modules/.tmp/tsconfig.node.tsbuildinfo",
    "target": "es2023",
    "lib": ["ES2023"],
    "types": ["node"],
    "skipLibCheck": true,

    /* Bundler mode */
    "module": "nodenext",
    "allowImportingTsExtensions": true,
    "verbatimModuleSyntax": true,
    "moduleDetection": "force",
    "noEmit": true,

    /* Linting */
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "erasableSyntaxOnly": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["vite.config.ts", "vitest.config.ts", "pwa-assets.config.ts"]
}
```

**Check it:**

```bash
npm run build
ls dist
npm run preview          # http://localhost:4173/training-hub/
```

The build ends with `PWA v2.0.0 … precache 14 entries`, and `dist/` holds `sw.js`,
`manifest.webmanifest`, `apple-touch-icon-180x180.png` and the `pwa-*.png` icons. The preview
serves the built app with the same data middleware.

### Step B12 — `CLAUDE.md`, `README.md`, and deploy (on GitHub; not run for real)

`CLAUDE.md`: the developer's brief for this repo.

```markdown
# CLAUDE.md — training-hub

A personal training app: a Vue 3 + TypeScript PWA, served by GitHub Pages at
`/training-hub/`. It only reads. Everything it shows comes from the training-data repo, which
Pages serves at `/training-data/` on the same origin.

## Where the data comes from

| Path under `/training-data/` | What it is | Read by |
|---|---|---|
| `tables/activities-YYYY.csv`, `tables/daily-YYYY.csv` | one row per session, one row per day | `src/data/tables.ts` |
| `raw/activities/YYYY/MM/<fit>` | the original FIT file; `fit` in the activities table names it | `src/data/fit.ts` |
| `plan/<monday>.json` | the week as data, written by Claude at a review | `src/data/plan.ts` |
| `PLAN.md`, `LOG.md`, `ATHLETE.md` | the coaching documents | `src/data/docs.ts` |

- Columns are read by name. A blank cell is `null`: Garmin has no value, which is not zero.
- `src/data/plan.ts` mirrors `schema/plan-week.schema.json` in training-data. Change the two
  together.
- In development, `vite.config.ts` serves the sibling clone `../training-data` at the same path
  (`TRAINING_DATA_DIR` overrides it). The tests read the same files from disk.

## Commands

```bash
npm run dev       # http://localhost:5173/training-hub/
npm test          # vitest, against ../training-data
npm run build     # type-check (vue-tsc), then build to dist/
npm run preview   # the built app, service worker included
```

## Rules

- Never write to training-data from here. The coach (Claude, in training-data) writes; this app
  shows.
- Numbers the app computes itself are labelled as computed: guardrails, planned vs done,
  weekly totals, zone shares, the aerobic trend. Everything else is Garmin's own.
- The colours are the dataviz reference palette in `src/style.css`. Disciplines keep a fixed
  order (`src/lib/sports.ts`), which is also their colour order.
- Every chart sits in a `ChartCard`, so it has a table view.
- The user types the code in from a plan doc (`docs/implementation-plan-vN.md`); write the doc,
  not `src/`, unless asked.
```

`README.md`:

```markdown
# training-hub

A personal training app on top of [training-data](../training-data): today's readiness and
guardrails, the week planned against done, each session's charts and laps, trends, the race,
and the coach's log. A PWA: add it to the Home Screen from Safari.

It reads training-data's files at run time, so a sync shows up without a deploy. Pushing to
`main` here rebuilds and redeploys the app itself (`.github/workflows/deploy.yml`).

```bash
npm install
npm run dev       # needs ../training-data next to this folder
npm test
```

See `CLAUDE.md` for the layout and the rules.
```

`.github/workflows/deploy.yml`. It builds and publishes on every push to `main`. The data isn't
part of the build: the app reads training-data's site when it runs.

```yaml
# Build the app and publish it to GitHub Pages on every push to main.
# The data is not part of the build: the app reads training-data's own Pages site when it runs.
name: Deploy

on:
  push:
    branches: [main]
  workflow_dispatch: # a manual "Run workflow" button

permissions:
  contents: read
  pages: write # publish to Pages
  id-token: write # prove to Pages that this run is this repo's

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version-file: .node-version
          cache: npm
      - run: npm ci
      - run: npm run build
      - uses: actions/upload-pages-artifact@v5
        with:
          path: dist

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v5
```

On GitHub:
1. Create a **public** repository named `training-hub`, with no README, `.gitignore` or licence.
   The scaffold has its own.
2. In its **Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions**.

Then push:

```bash
git add -A && git commit -m "feat: training hub, phase 1"
git remote add origin git@github.com:anaverage-enri/training-hub.git
git push -u origin main
```

**Check it:** the **Actions** tab shows *Deploy* green, and
`https://anaverage-enri.github.io/training-hub/` opens on Today.

### Step B13 — On your iPhone (not run for real)

1. Open `https://anaverage-enri.github.io/training-hub/` in Safari.
2. Tap **Share → Add to Home Screen**. On iOS 26 it opens as a web app by default.
3. Open it from the icon. It runs full screen, without Safari's bars.
4. Turn on airplane mode and reopen it. The last data is still there.

---

## Part 5 — Verification, end to end

| Check | How | Expect |
|---|---|---|
| Week files are valid | `uv run python -m training_data.plan` | a ✓ line per file, exit 0 |
| Every session finds its FIT | the A5 one-liner | two zeros |
| Pages serves the data | `curl -sI https://anaverage-enri.github.io/training-data/tables/daily-2026.csv` | `HTTP/2 200` |
| The logic matches your reviews | `npm test` in `training-hub` | `Tests  12 passed (12)` |
| The numbers match the tables | the Galaxy Run on Session | 2:08:06 (2:08), 21.00 km, laps as in `ATHLETE.md` |
| The guardrails match `LOG.md` | `checks(…, '2026-11-24')`, which a test pins | HRV under the floor 4 days running, readiness under 30 on 4 of 5 mornings |
| Install and offline | B13 | opens from the icon; airplane mode shows the last data |
| Fresh data, no deploy | after the next sync push, reopen Today | the new day within about 10 minutes (Pages caches files for 10) |

---

## Part 6 — Worth knowing

- **The app shows only what's pushed.** A review's `LOG.md` and week file reach the phone after
  the next sync. To publish at once, run `./bin/sync.sh` at the end of a review.
- **Mornings show yesterday until a sync runs.** The 22:30 sync brings each day's sleep and
  readiness that evening. For a fresh Today, run `./bin/sync.sh` after you wake, until Phase 2's
  morning run does it for you.
- **W5 is the next week file.** From Monday, Today and Week show no plan until it exists. The new
  section in `CLAUDE.md` asks Claude to write it at tomorrow's review.
- **Pool swims have no pace chart.** Their records carry no speed. The laps table has each
  interval's pace per 100 m.
- **Sports Garmin adds later fall into Other.** For example, if a ride ever records as
  `indoor_cycling`, add the key to `src/lib/sports.ts`.
- **Multisport is still untested,** as in v4. After the first brick recorded as one activity,
  check which rows the tables hold before trusting that week's hours.
- **The aerobic trend's results live in `localStorage`.** Clearing the site's data in Safari
  recomputes them.
- **Pages caps a site at 1 GB.** The repo grows about 100 MB a year, mostly FIT files, so that
  limit is years away.
- **There's no input in v1.** Check-ins and pain scores still go to Claude in chat.
- **`src/data/plan.ts` and the JSON Schema are two copies of one format.** Change them in the
  same sitting.

---

## Appendix — Phase 2, the Coach's take (the next plan)

Not built here. In order:

1. **A spike.** Does `claude -p` get your plan login from the keychain when launchd runs it? Try
   it with `--allowedTools` and `--permission-prompts none`. If it can't, the fallback is GitHub
   Actions with a token from `claude setup-token`, which also runs on your plan.
2. **`schema/take.schema.json`.** A headline, positives, watch points and the next session.
   `claude -p --json-schema` writes `coach/takes/<activity_id>.json` for each new session.
3. **`bin/sync.sh` runs the takes after the data push,** so a failure there can never block the
   data. `DATA` gains `coach`.
4. **A morning launchd run,** so Today and the take on a morning session are ready before the
   day starts.
5. **A Coach's take card** on the Session screen, read from `coach/takes/`.
