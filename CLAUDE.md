# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Django 5 + SimpleDomControl (SDC) app that generates personalized climbing/bouldering training plans. Users declare their weekly availability and climbing grade; the app generates a week of workouts and the exercises that fill them.

Python is managed by Poetry (>=3.13), JS by Yarn (Node 22, ESM). The frontend is **not** a SPA framework — it is SDC, a Django-integrated controller system described below.

## Commands

```bash
# Python
poetry install --no-root
./manage.py migrate
./manage.py runserver
./manage.py test main_app                              # all Django tests
./manage.py test main_app.tests.UserTestCase.test_week  # single test

# Frontend
yarn install
yarn develop        # gulp watch: scss + webpack, rebuilds on change
yarn build          # production bundle
yarn sdc_test       # jest (see caveat below)
yarn sdc_test -t "Load Content"   # single test by name

# Seeding (order matters — pattern_seed depends on nothing, test_seed creates the admin)
./manage.py test_seed            # admin@example.com / 1234qweR! + ~100 gyms
./manage.py pattern_seed         # exercises, stretches, WorkoutPatterns
./manage.py create_exercise_seed # regenerate main_app/fixtures/Exercise.json FROM the current DB
```

`yarn sdc_test` is not a plain unit-test run. Its `globalSetup` (`Assets/tests/config/pre-test-setup.js`) dumps the default DB, spawns a **real Django dev server on port 8765** against a separate `jest` SQLite database (`test_db.sqlite3`, selected via `DJANGO_DATABASE=jest`), migrates, flushes, and reloads the dump. It requires `Assets/.sdc_python_env` to contain a valid `PYTHON` path — that file is gitignored, so on a fresh checkout run `./manage.py sdc_init` first. Server logs land in `Assets/tests/logs/`.

## SDC architecture

Understanding the symlink layout is a prerequisite for editing anything in the frontend.

**Source of truth lives in the Django app, not in `Assets/`.** `./manage.py sdc_update_links` builds symlinks so webpack sees one tree:

- `Assets/src/main_app` → `main_app/Assets/src/main_app`
- `main_app/Assets/src/main_app/controller/<name>/<name>.html` → `main_app/templates/main_app/sdc/<name>.html`

So a controller directory holds a real `.js` and `.scss` plus a **symlinked `.html` that is actually a Django template**. Edit the template at its real path under `main_app/templates/`. Everything symlinked is listed in `.gitignore` — if a path appears there, it is generated, and editing it edits the wrong file. Re-run `sdc_update_links` after pulling or adding controllers.

**A controller is four coupled pieces** — adding one by hand means touching all of them, so prefer `./manage.py sdc_cc -c <snake_name> -a main_app`, which wires them up:

1. `main_app/sdc_views.py` — an `SDCView` subclass whose `get_content()` renders the template
2. `main_app/sdc_urls.py` — a path under `/sdc_view/main_app/`, name prefixed `scd_view_` (note the SDC typo; keep it)
3. `main_app/Assets/src/main_app/controller/<name>/<name>.js` — an `AbstractSDC` subclass whose `contentUrl` must match that path, ending in `app.register(Controller)`
4. `main_app/Assets/src/main_app/main_app.organizer.js` — the import that makes it load

Registration derives a custom element from the class name: `CalenderViewController` → `<calender-view>`. Controllers use lifecycle hooks (`onInit`, `onLoad`, `willShow`, `onRefresh`, `onRemove`) and may return JSX from methods. Mixins are attached via `.addMixin('sdc-detail-view')`.

**Models are mirrored into JS.** Every Django model inheriting `SdcModel` declares a `_SdcMeta` (form paths, list/detail template paths) plus `is_authorised`/`get_queryset` classmethods, which SDC uses to serve CRUD over the wire. `./manage.py sdc_make_model_js` generates the matching `Assets/src/models/*.js` — **these are generated; never hand-edit them.** Regenerate after any model field change, and register new ones in `Assets/src/models/src.js`. Controllers query them with `this.querySet('UserSettings', {user__id: id})`.

`BoulderadoTrainer/settings.py` extends `base_settings.py` (not the reverse) and adds the SDC/channels/daphne stack. `SERVER_CALL_VIA_WEB_SOCKET = False`, so SDC calls go over HTTP.

## Workout generation pipeline

This is the domain core and it spans `main_app/models.py` end to end. Reading one model in isolation will not explain it.

`UserSettings` holds per-weekday availability (`no` / `home` / `gym` / `outdoor`) and climbing grades. Two derived fields drive everything:

- **`calculate_points()`** → `workout_points`, scaled from `bouldering_grade`/`climbing_grade` against `MAX_POINTS = 220000`.
- **`organize_week()`** → `workout_plan`, an encoded string `"<factor>:<7 comma-separated codes>"`. Codes: `a` alternating, `m` max strength, `e` endurance, `-` climbing, `+` climbing+workout, `_` rest. Gym days alternate `+`/`-`; home days between gym days alternate `e`/`m`; the factor decays as the week gets fuller (floor 0.8).

`plan_day(day)` reads that plan and builds the object graph:

```
ExerciseDay (one per user per date, unique_together)
└── ExercisePlan (e_type from the plan code, strain rotating a→l→c across days)
    └── ExerciseSet ×3 — warm (points//2), main (points), cool (MAX_POINTS//5)
        └── ExerciseElement ×N (exercise + amount + order)
```

`ExerciseSet.create_new()` picks a random `WorkoutPattern` matching the set type, expands `pattern`×`repetition` into per-exercise point shares via `get_normalized_pattern()`, then calls `random_pick_exercises()` — a **weighted** random walk where an exercise's weight is its strain value for the day's target region, biased by `endurance_to_maximum_strength` in the direction of the day's `e_type`. Repetition count is `ceil(share / exercise.points())`.

`Exercise.points()` is the unit that ties it together: `100 × intensity_factor`, scaled by the endurance/max-strength ratio, then split across arms/legs/core by that exercise's strain share. Changing a strain value changes both selection probability and rep counts.

## Exercise seed data

Two sources feed the same table, and they disagree — know which wins:

- `main_app/fixtures/Exercise.json` — a `dumpdata` snapshot of someone's dev DB (28 rows: 8 main exercises, 20 stretches), with images under `main_app/fixtures/media/exercises/`. It is *generated*, not curated.
- `main_app/management/commands/utils/strtchings.py` — the authored source for the 20 stretches.

`pattern_seed.fill_pattern()` loads the fixture first, then overwrites every stretch from `strtchings.py`, so for stretches the Python file wins and a stale fixture is harmless. The 8 main exercises exist only in the fixture. Images are written on creation only — re-saving them would mint new randomly-suffixed files and orphan the old ones.

`fill_pattern()` also recomputes `warm`/`cool`/`main` on all exercises after loading, so those booleans in the fixture are discarded.

## Conventions

- Model choice constants live in `main_app/options.py` (`WORKOUT_TYPE`, `STRAIN`, `FONT_GRADES`, `UIAA_GRADES`) — grades are stored as **indices into those lists**, with `-1` meaning "I don't climb/boulder".
- `SdcUser` is the custom auth model, keyed on email; saving a new one auto-creates its `UserSettings`.
- User-facing strings use `gettext_lazy as _`.
