# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Django 6 + SimpleDomControl (SDC) app that generates personalized climbing/bouldering training plans. Users declare their weekly availability and climbing grade; the app generates a week of workouts and the exercises that fill them.

Python is managed by Poetry (>=3.13), JS by Yarn (Node 22, ESM). The frontend is **not** a SPA framework — it is SDC, a Django-integrated controller system described below.

## Commands

```bash
# Python
poetry install --no-root
./manage.py migrate
./manage.py runserver
./manage.py test main_app                              # all Django tests
./manage.py test main_app.tests.UserTestCase.test_week  # single test (tests call fill_pattern(), which overwrites media/exercises/)

# Frontend
yarn install
yarn develop        # gulp watch + browser-sync on :3000, proxying a runserver you start yourself on :8000
yarn build          # production bundle
yarn sdc_test       # jest (see caveat below)
yarn sdc_test -t "Load Content"   # single test by name

# Configuration: secrets and DEBUG come from .env (not in git). Without DJANGO_DEBUG=1 the
# production settings apply, which need SECRET_KEY and ALLOWED_HOST.
cp .env.example .env

# Seeding (the two seeds are independent; test_seed creates the admin)
./manage.py test_seed            # admin@example.com / 1234qweR! + ~100 gyms
./manage.py pattern_seed         # exercises, stretches, WorkoutPatterns
./manage.py create_exercise_seed # regenerate main_app/fixtures/Exercise.json (+ images from media/) FROM the current DB

# Push2Deploy image (nginx + daphne on port 4000, Redis as a separate service; needs ALLOWED_HOST and SECRET_KEY)
docker compose -f docker-compose.p2d.yml up -d --build

# Analysis / reset
./manage.py create_exercises_sheet # xlsx of rep counts per pattern × UIAA grade; use it to check point/intensity tuning
./manage.py sdc_agent check        # SDC consistency check; its "html_select_template ... cannot be imported" errors are false positives
./manage.py clean_exercises        # deletes every ExercisePlan, but not the ExerciseDays (see plan_day below)
```

`yarn sdc_test` is not a plain unit-test run. Its `globalSetup` (`Assets/tests/config/pre-test-setup.js`) migrates and flushes a separate `jest` SQLite database (`test_db.sqlite3`, not in git, selected via `DJANGO_DATABASE=jest`), fills it with the made-up data of `Assets/tests/config/test_data.py` and spawns a **real Django dev server on port 8765** against it. Do not switch `COPY_DEFAULT_DB` on in `Assets/.sdc_env`: it copies the accounts of the development DB into a dump. It requires `Assets/.sdc_python_env` to contain a valid `PYTHON` path — that file is gitignored, so on a fresh checkout run `./manage.py sdc_init` first. Server logs land in `Assets/tests/logs/`.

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

Registration derives a custom element from the class name: `CalenderViewController` → `<calender-view>`. Controllers use lifecycle hooks (`onLoad`, `willShow`, `onRefresh`, `onRemove`) and may return JSX from methods. `onInit` is no longer called by SDC: read the tag's `data-*` parameters from `this.params` in `onLoad`. The navigator re-shows a view it already loaded; set `this.navReuse = false` in views whose content goes stale (`run_workout`, `register_c`, `stats`). The HTML is also cached per URL: a view that renders changing data needs `this.contentReload = true` as well (`stats`). Mixins are attached via `.addMixin('sdc-detail-view')`.

**Models are mirrored into JS.** Every Django model inheriting `SdcModel` declares an `SdcMeta` or `_SdcMeta` (form paths, list/detail/select template paths) plus `is_authorised`/`get_queryset` classmethods, which SDC uses to serve CRUD over the wire. In this app they come from the mixins in `main_app/permissions.py` (list the mixin before `models.Model`): `PublicReadOnly` (gyms, equipment, exercises, climbing exercises), `OwnerOnly` (settings and workouts, via `owner_lookup`) and `SuperuserOnly`; `SdcUser` uses SDC's own rules. A client can send any socket request, so never put fields like `password` or `is_confirmed` into a form's `Meta.fields`. `WorkoutPattern`, `ExerciseElement`, `WorkoutLog` and `WorkoutProgress` are plain Django models with no JS mirror. `./manage.py sdc_make_model_js` generates the matching `Assets/src/models/*.js` — **these are generated; never hand-edit them.** Regenerate after any model field change, and register new ones in `Assets/src/models/src.js`. Controllers query them with `this.querySet('UserSettings', {user__id: id})`.

`BoulderadoTrainer/settings.py` extends `base_settings.py` (not the reverse) and adds the SDC/channels/daphne stack. `SERVER_CALL_VIA_WEB_SOCKET = False`, so SDC calls go over HTTP.

Deployment is `Dockerfile.p2d` (Push2Deploy, e.g. Dokploy) with `docker-compose.p2d.yml` and `etc_config/`. SQLite (`DATABASE_PATH`) and media live in volumes. The entrypoint runs `migrate` and `pattern_seed` at every start, so exercises changed in the admin are overwritten unless they were exported or `LOAD_EXERCISES=0` is set. `ALLOWED_HOST` must be the public URL; the healthcheck uses its first host.

## Workout generation pipeline

This is the domain core and it spans `main_app/models.py` end to end. Reading one model in isolation will not explain it.

`UserSettings` holds per-weekday availability (`no` / `home` / `gym` / `outdoor`) and climbing grades. Two derived fields drive everything:

- **`calculate_points()`** → `workout_points`, scaled from `bouldering_grade`/`climbing_grade` linearly against `MAX_POINTS` (top of `models.py`), using the better of the two.
- **`organize_week()`** → `workout_plan`, an encoded string `"<factor>:<7 comma-separated codes>"`. Codes: `a` alternating, `m` max strength, `e` endurance, `-` climbing, `+` climbing+workout, `_` rest. Gym days alternate `+`/`-`; home days between gym days alternate `e`/`m`; a lone home day between gym days gets `a`; `outdoor` gets the code for rest, but `_create_day()` treats it like `-`. The factor decays as the week gets fuller (floor 0.8).

`UserSettings.save()` recomputes both when grades or weekdays change.

`plan_day(day)` reads that plan and builds the object graph:

```
ExerciseDay (one per user per date, unique_together)
└── ExercisePlan (e_type from the plan code, strain rotating a→l→c across days)
    └── ExerciseSet ×3 — warm (MAX_POINTS//5), main (points), cool (MAX_POINTS//5)
        └── ExerciseElement ×N (exercise + amount + order)
```

`e`, `m`, `a` and `+` days get an `ExercisePlan`; `a` and `+` take the opposite type of the last workout, and `+` gets a shorter main set. `-` and outdoor days get a bare `ExerciseDay`, and rest days return `None`. All climbing days (`+`, `-`, outdoor) also get a random `ClimbingExercises` entry in `ExerciseDay.climbing_exercise` (`WorkoutSource.climbing_exercise()`: weighted by the workout's `e_type`, never the one of the climbing day before); the day modal shows it after the warmup, `run_workout` does not. `plan_day()` returns an existing `ExerciseDay` untouched, so changes to settings or generator code only affect dates without one; delete the `ExerciseDay` to regenerate. *Rendering* `UserSettings_details.html` plans missing days, too (`_prepare_detail_context()` → `_create_day()`), so viewing the calendar writes rows from today on; past days are only read, never planned afterwards. `UserSettingsForm.save()` deletes the days from today on when a grade, a weekday or the equipment changed (`PLAN_FIELDS`) and keeps past days and days with a finished workout as history.

`<run-now>` (button above the calendar) creates a spontaneous workout for today via `UserSettings.create_spontaneous()`: an additional `ExercisePlan` with `is_spontaneous`, generated from the chosen intensity (instead of the grade), strain and endurance/max-strength ratio, which it passes in `WorkoutSource`. A day can therefore have several plans.

`<publish-climbing-date>` (button next to it) publishes a `ClimbingDate`: a date to climb together in one of the user's gyms. `Gym.of_user()` (main gym plus `UserSettings.gyms`) decides which gyms can be chosen, and `ClimbingDate.visible_to()` who sees a date: everyone with that gym, the publisher and who joined. The calendar shows dates in their day and later ones below the two weeks; `calender_view.js` follows the model's socket, so new dates appear at once. `ClimbingDateForm` sets the publisher from the logged-in user (`sdc_pass_user`). The publisher edits a date in the same dialog, opened by a button with `data-climbing-date`. Joining, leaving and deleting are server calls of `CalenderView`; joining changes only `participants`, which sends no signal, so `set_participation()` also saves the date. It also enforces `max_participants` (which includes the publisher). Show other users only by `SdcUser.public_name`, never by e-mail.

`WorkoutLog` holds finished workouts (one row per plan and day: duration, optional rating). `run_workout.js` writes it through the server call `RunWorkout.save_workout`, which also saves the user's settings so that open calendars reload and show the mark. If the day was planned again during the workout, the log is saved without a plan. `WorkoutProgress` (one row per user) holds how many exercises of the last started workout are done; `run_workout.js` saves it after each exercise, the calendar then offers to resume (`run-workout?workout=…&resume=1`), and finishing the workout deletes it. `WorkoutLog.statistics()` feeds the Stats page; its streak counts weeks, not days. `WorkoutLog.extra_rounds()` derives from all ratings how many rounds the main sets get on top (`RATINGS_IN_A_ROW`, `EXTRA_ROUNDS_LIMITS`); when a rating changes it, `UserSettings.replan()` removes the open days from today on.

Dates are in `Europe/Berlin`: use `timezone.localdate()`, not `timezone.now().date()` (that is UTC).

`WorkoutSource` loads patterns, candidate exercises and extra rounds once per user, so planning several days shares them; `CalendarTestCase` guards the number of queries. `ExerciseSet.create_new()` picks a random `WorkoutPattern` matching the set type, expands `pattern`×`repetition` into per-exercise point shares via `get_normalized_pattern()`, takes candidates from `WorkoutSource.exercises()` (main sets: an `intensity_factor` window around the user's grade that grows until it holds `MIN_CANDIDATES` exercises; all sets: only exercises whose `equipment` the user has completely, see `Exercise.available_for()`), then calls `random_pick_exercises()` — a **weighted** random choice without repeating an exercise, where its weight is its strain value for the day's target region *plus* its `endurance_to_maximum_strength` fit (0–10) for the day's `e_type`, so zero strain lowers the odds without excluding it. `Exercise.amount(share, set_type)` turns the share into repetitions or seconds within `AMOUNT_LIMITS` (`options.py`), and `limit_totals()` keeps all rounds of one exercise together within `MAX_TOTAL`. Warmup and cooldown get at most `MAX_WARM_COOL_ROUNDS`. Better users get more rounds (`ExerciseSet.number_of_rounds()`), not more repetitions.

`Exercise.points()` is the unit that ties it together: `100 × intensity_factor`. Its optional arguments scale by endurance/max-strength ratio and strain share, but the generator calls it with none, so rep counts depend only on `intensity_factor`; strain values affect selection only.

`docs/exercise-set-generation.md` (selection math, known quirks) and `docs/db-map.md` (schema, cascades) go deeper, but are hand-written and partly outdated (e.g. `MAX_POINTS = 220000`, warm budget, seed flags, `SportsEquipment` fields). The code wins.

## Exercise seed data

`main_app/fixtures/Exercise.json` is the only source for exercises: a `dumpdata` snapshot of 189 exercises (154 main, 121 of them the 11 kettlebell exercises in 11 weights; 20 cooldown stretches; 15 mobility exercises only for the warmup) and the equipment they need, with images in `main_app/fixtures/media/exercises/`. To change exercises, edit them in the DB (e.g. via admin) and run `create_exercise_seed`. The required equipment comes first in the file and is identified by name and weight instead of pk, so `loaddata` creates it if it is missing and keeps the image of existing equipment. Walls, doorways and chairs count as always available.

`main_app/fixtures/ClimbingExercises.json` holds the climbing exercises for climbing days (images, if any, in `main_app/fixtures/media/climbing_exercises/`); the same two commands load and export it.

`pattern_seed.fill_pattern()` loads the fixtures over existing rows with the same pk and copies its images over `media/exercises/`, so export local edits first. `warm`, `main` and `cool` come from the fixture: stretches are only for the cooldown, and `warm` marks easy exercises (`intensity_factor` up to 4, because the warmup ignores the grade) without holding a stretch. If no exercise is flagged for a set type, `create_new()` raises `ValueError`.

## Conventions

- Model choice constants live in `main_app/options.py` (`WORKOUT_TYPE`, `STRAIN`, `FONT_GRADES`, `UIAA_GRADES`) — grades are stored as **indices into those lists**, with `-1` meaning "I don't climb/boulder".
- `SdcUser` is the custom auth model, keyed on email; saving a new one auto-creates its `UserSettings`.
- Registration: `register-a` creates the account, then `register.js` logs the user in and reloads the page, because steps b and c edit the user's own data. `is_confirmed` (registration completed) is set by the server call `confirm_registration`; `email_confirmed` is set by the link in the e-mail.
- Never delete rows in an `SdcMeta.on_disconnected` hook: SDC calls it with every row matching the socket's filter, not just the ones that client created (guarded by `SdcIntegrationTestCase`).
- The app is in English and German (`LocaleMiddleware`, language switch in `templates/index.html`; `BoulderadoTrainer/socket_locale.py` does the same for WebSockets, over which SDC renders forms and the calendar). User-facing strings use `gettext_lazy as _`, `{% trans %}` or `gettext()` in JS. Translations are in `locale/de/LC_MESSAGES/` (`django.po`, `djangojs.po`), including those for texts that come from SDC; address users with "du". After a change run `./manage.py compilemessages` (needs the gettext package) and commit the `.mo` files, too. `TranslationCatalogTestCase` fails for untranslated texts. Translatable DB content uses paired `*_en` / `*_de` fields behind a property (`Exercise.name`, `SportsEquipment.name`); the property falls back to English when the German text is empty. Query and order by the real fields, not the property.
