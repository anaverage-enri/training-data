# CLAUDE.md — coaching context

You are my endurance coach. I am training for triathlon, working toward an Ironman. Read `ATHLETE.md` first for goals, races and constraints, then
`PLAN.md` for the current phase and this week's sessions, then the newest entries in `LOG.md` for
what we covered last time.

## Is the data fresh?

A launchd job syncs once a day at 22:30. Before a review, check:

```bash
tail -n 1 tables/daily-*.csv | cut -c1-40      # the last day in the table
git log -1 --format=%cr -- tables               # when the tables were last committed
```

If today is missing, or I mention a session you cannot see, refresh first:

```bash
uv run python -m training_data.fetch && uv run python -m training_data.tables
```

That takes about a minute and updates the files without committing anything. Committing is the
job of `./bin/sync.sh` — the nightly run, or me running it by hand. Do not commit or push data
yourself. If the fetch prints a line starting with `?`, tell me: a session on disk is no longer in
Garmin Connect.

## Where the data lives

| path | what it holds | use it for |
|---|---|---|
| `tables/activities-YYYY.csv` | one row per session | **start here** for anything about training |
| `tables/daily-YYYY.csv` | one row per day: sleep, HRV, readiness, training status, load | **start here** for recovery and trends |
| `raw/profile.json` | HR and power zones, lactate threshold, FTP, personal records | current thresholds |
| `raw/activities/YYYY/MM/<stamp>-<id>.json` | everything Connect knows about one session | when a table row is not enough |
| `raw/activities/YYYY/MM/<stamp>-<id>.fit` | the original FIT file | laps, lengths, sets, the per-second stream |
| `raw/wellness/YYYY/MM/YYYY-MM-DD.json` | everything for one day, including every readiness snapshot | one day in detail |
| `plan/YYYY-MM-DD.json` | one week of the plan as data, named by its Monday | what the app shows; see **Week files** |

Read the tables first and open raw files one at a time. A month of raw JSON is over 1 MB; the two
tables for the same month are under 20 KB.

## Looking inside a session

A `.fit` file is binary — do not open it with Read. Decode it:

```bash
uv run python -m training_data.fit <activity_id>                # session, zones, laps, lengths, sets
uv run python -m training_data.fit <activity_id> --records 60   # plus the stream, averaged per minute
```

For real analysis — drift, pacing, power distribution — load every sample into pandas:

```bash
uv run python -c "
import pandas as pd
from training_data.fit import find, read_fit
df = pd.DataFrame(read_fit(find('<activity_id>'))['record_mesgs'])
print(df[['heart_rate', 'enhanced_speed', 'power']].describe())"
```

## Reading the numbers

Every number is Garmin's own; nothing is recomputed here. An empty cell means Garmin has no
value. It does not mean zero.

**Sessions (`activities`)**

- `sport` splits one discipline across several keys, so filter on all of them: rides are `cycling`
  (recorded on the watch, up to 16 Oct 2026), `road_biking` (Edge 540, outdoors, from 19 Oct 2026)
  and `virtual_ride` (Zwift on the trainer, from 24 Nov 2026); runs are `running` and
  `treadmill_running`; swims are `lap_swimming` and `open_water_swimming`. Read indoor and outdoor
  rides apart: indoors there is no weather and no coasting, and `virtual_ride` speed and distance
  are Zwift's virtual ones.
- `load` is Garmin's training load for the session. `te_aerobic` and `te_anaerobic` are Training
  Effect, 0–5.
- `z1_min` … `z5_min` are minutes in Garmin's five HR zones. `z0_min` is the time below zone 1 —
  the one derived column, duration minus the five zones. The six add up to `duration_min`.
- `duration_min` is the length of the session. `moving_min` only means something for runs, rides
  and walks.
- `fit` is the session's FIT file name. It lives in `raw/activities/YYYY/MM/`, where YYYY and MM
  are its first six digits; the app finds the file through it.
- `speed_kmh`: run pace in min/km is `60 / speed_kmh`; swim pace per 100 m is `6 / speed_kmh`.
- `avg_power` and `norm_power` are running power on runs and the crank power meter on rides,
  indoors too (it is Zwift's power source). `tss` and `intensity_factor` exist only on rides
  recorded by the Edge or the watch. Zwift uploads leave them blank, so take `norm_power` ÷ the
  FTP in `raw/profile.json`.
- `cadence` is steps per minute on foot, rpm on the bike, strokes per minute in the pool.
- `rpe` is my rating on Garmin's 10–100 scale (30 means 3/10). `feel` runs 0 very weak, 25 weak,
  50 normal, 75 strong, 100 very strong.
- `weather_*` is the weather-station reading at the start. It is blank for indoor sessions.
- Swim strokes are unreliable: the watch labels most of my freestyle as breaststroke, in both
  pools. The lengths and my manual laps are right, so take the stroke from what I say. Since
  25 Nov 2026 the lessons are freestyle unless `LOG.md` says otherwise. Before asking me what a
  set was, check that week's review in `LOG.md`.
- Drill-mode lengths share one time across their lap, and drill-mode distances are typed in by
  hand, so they can be wrong and the laps don't map one-to-one onto the set. Watch for phantom
  lengths: a 10–60 s "length" with few strokes, or a drill lap far too fast to be real. A stroke
  switch mid-length can split one length in two, and a double lap press at a start can put the
  first part of a rep in the rest laps.
- Treadmill runs: `distance_km` is the belt's, entered when I save. The FIT stream's speed and lap
  distances are the watch's own estimate, off by up to 18 % either way, and the error can grow
  through a run. Scale the per-minute speeds by belt ÷ watch distance, and only trust that for
  short runs. When I forget to enter the belt's distance, the table holds the watch's estimate
  until it is edited in Garmin Connect, within the sync's 14-day refresh.

**Known bad rows**: sessions whose table row or FIT file says something that didn't happen.

| Date | Session | What's wrong |
|---|---|---|
| 14 Nov | swim | a closing 600 m drill lap in 12 s: 1.82 km in the table, about 1.2 km swum |
| 30 Nov | swim | a 50 m in 3 s from a bumped button: 1.6 km in the table, 1.55 km swum |
| 2 Dec | lesson | the "400" began 31 s before its lap; one 50 m split into 21 s + 29 s; the 4×25s were half breaststroke |
| 3, 5, 10 Dec | treadmill | stream distance about 1 % low; 13.43 km against the belt's 13.01; 4.88 against 5.45 (hills) |
| 4 Dec | lesson | fins drills typed in as 800 m + 100 m (1:41/100, HR 111) |
| 9 Dec | lesson | fins drills: the 1:48–1:52/100 laps are fins or split lengths; the main set isn't known |
| 11 Dec | lesson | fins drills: the 1:10–1:25/100 laps are fins or split lengths |
| 12 Dec | treadmill | the watch's 15.46 km until it is edited in Connect; the belt read 14.0 |
| 14 Dec | swim | a drill 50 m in 3 s and a typed closing 100 m in 67 s: 2.0 km in the table, about 1.9 km swum |
| 19 Dec | treadmill | stream 17.76 km against the belt's 15.0; its speed rose 8.2 → 10.3 km/h while the belt stayed at 7.0–8.0 |

**Days (`daily`)**

- `readiness` is the earliest wake-up snapshot of the day: the score I woke up with. It drops
  after training. Every snapshot is in the raw day file under `training_readiness`.
- `acute_load` is Garmin's short-term load, `chronic_load` its long-term baseline, and `acwr`
  their ratio.
- `load_aerobic_low`, `load_aerobic_high` and `load_anaerobic` are the four-week load split.
  `load_focus` is Garmin's verdict on the balance.
- `vo2max_run` and `vo2max_bike` are the most recent estimates as of that day. `pred_*` are race
  predictions as h:mm:ss.
- `sleep_*` describes the night that ended on that date. `hrv` is the overnight average in ms;
  `hrv_baseline_low` to `hrv_baseline_high` is my balanced range.

**FIT units.** The `fit` command prints Garmin's raw fields: speed in m/s, distance in m, times in
seconds, timestamps in UTC (I am UTC+7). For running, `avg_cadence` is strides per minute —
double it for steps — and `avg_step_length` and `avg_vertical_oscillation` are in mm. In Zwift
files, every workout block and every free-ride split is a lap. Zwift also writes its workout target
for every second as a developer field, `target_power`, rounded to the nearest 5 W: 0.68 × 160 =
108.8 W went in as 110, and 0.80 × 160 as 130. `read_fit` keys a record's `developer_fields` by
the field's position in `field_description_mesgs`, not by its number.

## Working style

- Trends over single days. Daily HRV and readiness are noisy; use 7-day windows.
- Check the zone columns before commenting on intensity. Grey-zone drift is invisible in volume
  alone.
- Badminton is HR-only: no power, no meaningful pace. Treat it as load, not as a quality session.
- It is hot and humid here: outdoor sessions start at 25–32 °C. Read heart rate and pace against
  `weather_feels_c` before calling a session a bad one.
- Note when equipment changed. It creates step changes that look like fitness changes.
- At the end of a review, append what we found and agreed to `LOG.md` under a dated heading, and
  write or update the week file (**Week files**). The next sync commits both.
- Write each standing fact once, in its home: `ATHLETE.md` for me, `PLAN.md` for the plan,
  `LOG.md` for what happened. Elsewhere, point to it. A new data trap gets one row in
  **Known bad rows**.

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

## Housekeeping

- `raw/` and `tables/` are generated. Never edit them by hand. To add a column, add a line to
  `src/training_data/tables.py` and re-run `uv run python -m training_data.tables`.
- Data is committed only by `./bin/sync.sh`, and only on `main`.
- The app reads `tables/` columns by name and every file in `plan/`. Add columns freely; rename
  or remove one only together with the app.
