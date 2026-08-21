# How an Exercise Set is built

Everything below happens inside `ExerciseSet.create_new()` in `main_app/models.py:746`. That
one classmethod turns *a number of points* into *a concrete list of exercises with rep counts*.
It is called three times per training day and it is the only place in the codebase where an
exercise is chosen.

This sheet covers the math, then tabulates the resulting pick probabilities for the 36
exercises currently in `main_app/fixtures/Exercise.json`.

> Every number below was computed from `Exercise.json`, `pattern_seed.py`, `options.py` and
> `db.sqlite3` as they stand on **2026-08-21**. Nothing keeps this file in sync — **re-check it**
> after touching the fixture, the seed command, the grade lists, or `random_pick_exercises()`.

---

## The call chain

```
UserSettings.plan_day(day)                       models.py:302
├── calculate_points()      -> workout_points     models.py:264
├── organize_week()         -> workout_plan       models.py:270
└── ExercisePlan.new_set(user_settings, points)   models.py:625
    ├── ExerciseSet.create_new(.., points // 2,        'warm')
    ├── ExerciseSet.create_new(.., points,             'main')
    └── ExerciseSet.create_new(.., MAX_POINTS // 5,    'cool')
        ├── 1. pick a WorkoutPattern
        ├── 2. pattern.get_normalized_pattern(points)  -> point share per slot
        ├── 3. build the candidate Exercise queryset
        ├── 4. random_pick_exercises(...)              -> one exercise per pattern slot
        └── 5. ExerciseElement per slot, amount = ceil(share / exercise.points())
```

`ExercisePlan` — and therefore any `ExerciseSet` — is only created for plan codes `e`
(endurance) and `m` (max strength). Gym days (`+` / `-`) and rest days (`_`) produce an
`ExerciseDay` with no plan and no sets.

---

## Step 0 — the point budget

### `calculate_points()`

```python
points_boulder = MAX_POINTS * ceil(10 * (bouldering_grade + 1) / len(FONT_GRADES))   # 28 grades
points_climb   = MAX_POINTS * ceil(10 * (climbing_grade  + 1) / len(UIAA_GRADES))    # 30 grades
workout_points = max(points_boulder, points_climb) // 10
```

The `ceil` makes this a **step function**, not a continuous scale — `workout_points` only ever
takes 11 distinct values. Grades are stored as *indices* into `FONT_GRADES` / `UIAA_GRADES`,
with `-1` meaning "I don't climb/boulder".

| Boulder grade index | Font grade | multiplier | `workout_points` |
|---:|:---|---:|---:|
| -1 | not a boulderer | ×0 | 0 |
| 0 – 1 | 3 – 4 | ×1 | 22,000 |
| 2 – 4 | 4+ – 5A+ | ×2 | 44,000 |
| 5 – 7 | 5B – 5C | ×3 | 66,000 |
| 8 – 10 | 5C+ – 6A+ | ×4 | 88,000 |
| 11 – 13 | 6B – 6C | ×5 | 110,000 |
| 14 – 15 | 6C+ – 7A | ×6 | 132,000 |
| 16 – 18 | 7A+ – 7B+ | ×7 | 154,000 |
| 19 – 21 | 7C – 8A | ×8 | 176,000 |
| 22 – 24 | 8A+ – 8B+ | ×9 | 198,000 |
| 25 – 27 | 8C – 9A | ×10 | 220,000 |

### The weekly factor

`organize_week()` appends a factor to `workout_plan` (`"<factor>:<7 codes>"`):

```python
factor_decreaser = 0.2 * (number_of_home_days + number_of_gym_days)
factor           = max(0.8, 1 / (1 + factor_decreaser))
```

| `home` + `gym` days in the week | factor |
|---:|---:|
| 0 | 1.0000 |
| 1 | 0.8333 |
| 2 | 0.8000 |
| 3 | 0.8000 |
| 4 | 0.8000 |
| 5 | 0.8000 |
| 6 | 0.8000 |
| 7 | 0.8000 |

It bottoms out at **0.8 from two training days onward**, so in practice almost every user gets
`0.8`. Only `home` and `gym` days are counted — `outdoor` days contribute nothing (see
[Findings](#findings)). The day budget is then:

```python
points = int(workout_points * factor)
```

### Three sets, three budgets

| Set | Budget | Notes |
|---|---|---|
| `warm` | `points // 2` | scales with the user |
| `main` | `points` | scales with the user |
| `cool` | `MAX_POINTS // 5` = **44 000** | **constant** — same for a 3 and a 9A climber |

---

## Step 1 — pick a WorkoutPattern

```python
pattern = WorkoutPattern.objects.filter(**{set_type: True}).order_by('?').first()
```

A uniform random draw from the patterns flagged for that set type. A `WorkoutPattern` has two
comma-separated lists:

- `pattern` — the relative point weight of each **slot in one round**. Its length is
  `number_of_exercises`, and that is exactly how many distinct exercises get drawn.
- `repetition` — one entry per **round**; every slot in round *r* is scaled by `repetition[r]`.

`pattern_seed.fill_pattern()` writes eight literals but the table ends up with **seven rows**.
Two notes before reading it:

- The flags are the **opposite** of the variable names in that file. The list called
  `warm_cool_patern` is saved with `main=True, warm=False, cool=False`; the list called
  `main_patern` is saved with `warm=True, cool=True, main=False`.
- `WorkoutPattern` has `unique_together = ("pattern", "repetition")`, and
  `("1,1,1,1", "2,2,3,4,4")` appears in **both** lists. The second `get_or_create` finds the row
  the first one created and overwrites its flags, so that pattern ends up in the warm/cool pool
  only. This matches `db.sqlite3` today.

| Used for | `pattern` | `repetition` | exercises drawn | rounds | total slots |
|---|---|---|---:|---:|---:|
| `main` | `1,1,1,1,1,1,1,1` | `1,1,1` | 8 | 3 | 24 |
| `main` | `1,1,1,1,1,1,1,1` | `1,1,1,1` | 8 | 4 | 32 |
| `main` | `1,1,1,1` | `1,2,3,1,2,3` | 4 | 6 | 24 |
| `warm` + `cool` | `1,1,1,1,1,1,1,1,1` | `1` | 9 | 1 | 9 |
| `warm` + `cool` | `1,1,1,1` | `1,1,1,1` | 4 | 4 | 16 |
| `warm` + `cool` | `1,1,1,1,1,1` | `1,2,3` | 6 | 3 | 18 |
| `warm` + `cool` | `1,1,1,1` | `2,2,3,4,4` | 4 | 5 | 20 |

So a **main** set draws 8 exercises with probability 2/3 and 4 with probability 1/3; a
**warm-up** or **cooldown** draws 9, 4, 6 or 4 — 4 exercises half the time.

---

## Step 2 — normalize the pattern into point shares

```python
def get_normalized_pattern(self, points):
    pattern = []
    for r_factor in self.repetition_list:
        pattern += [x * r_factor for x in self.pattern_list]
    total = sum(pattern)
    return [round(x * points / total) for x in pattern]
```

Formally, for slot *i* of round *r*:

$$\text{share}_{r,i} = \text{round}\!\left(\frac{p_i \cdot q_r}{\sum_{r'} q_{r'} \sum_{i'} p_{i'}} \cdot P\right)$$

where $p$ is `pattern_list`, $q$ is `repetition_list` and $P$ is the set's point budget. The
shares sum back to $P$ up to rounding.

Because every seeded pattern is all-`1`s, $p_i$ is constant and the only thing that varies is
$q_r$ — later rounds simply get proportionally more points. Example, `1,1,1,1` × `2,2,3,4,4`
with `points = 44 000`:

| round | `repetition[r]` | share per slot |
|---:|---:|---:|
| 0 | 2 | 1 467 |
| 1 | 2 | 1 467 |
| 2 | 3 | 2 200 |
| 3 | 4 | 2 933 |
| 4 | 4 | 2 933 |

---

## Step 3 — build the candidate pool

```python
if set_type == 'main':
    current_state        = max(bouldering_grade / 28, climbing_grade / 30)
    mid_intensity_factor = floor(current_state * 10 + 0.5)
    min_intensity, max_intensity = max(0, mid - 2), min(11, mid + 2)
else:
    min_intensity, max_intensity = 0, 11

all_e = Exercise.objects.filter(
    intensity_factor__gt=min_intensity,      # strictly greater
    intensity_factor__lt=max_intensity,      # strictly less
    e_type__in=['r', 's'],
    **{set_type: True},
)
if not all_e.exists():
    all_e = Exercise.objects.filter(e_type__in=['r', 's'], **{set_type: True})   # fallback
```

Three filters stack:

1. **`set_type` flag** — `warm` / `cool` / `main` boolean on `Exercise`.
2. **`e_type in ('r', 's')`** — repetition- or second-based. `g` (gym) and `o` (outdoor) are
   excluded; no fixture row uses them, so this filter currently removes nothing.
3. **intensity window** — `main` only. The bounds are *exclusive*, so the admissible set is
   `{min+1 … max-1}` — normally the three values `{mid-1, mid, mid+1}`.

### Intensity windows over the whole grade range

Computed against the current fixture (`main=True`, 16 exercises), for a pure boulderer:

| Boulder grade index | Font | `mid` | admissible `intensity_factor` | pool size | pool |
|---:|:---|---:|:---|---:|---|
| -1 – 1 | none – 4 | 0 | 1 | 2 | Knee push-ups, Knees-up |
| 2 – 4 | 4+ – 5A+ | 1 | 1, 2 | 3 | Knee push-ups, Knees-up, Glute Bridge |
| 5 – 6 | 5B – 5B+ | 2 | 1, 2, 3 | 5 | Jumping-Jacks, Knee push-ups, Knees-up, Glute Bridge, Chair Squat |
| 7 – 9 | 5C – 6A | 3 | 2, 3, 4 | 5 | Squats, Jumping-Jacks, Glute Bridge, Superman, Chair Squat |
| 10 – 12 | 6A+ – 6B+ | 4 | 3, 4, 5 | 5 | Squats, Jumping-Jacks, Deep Squat, Superman, Chair Squat |
| 13 – 15 | 6C – 7A | 5 | 4, 5, 6 | 5 | Lounches, Squats, Push-up, Deep Squat, Superman |
| 16 – 18 | 7A+ – 7B+ | 6 | 5, 6, 7 | 6 | Sit-ups, Lounches, Crunches, Pull-up (Bar), Push-up, Deep Squat |
| 19 – 20 | 7C – 7C+ | 7 | 6, 7, 8 | 8 | Sit-ups, Lounches, Crunches, Pull-up (Bar), Push-up, Plank, Bench Dip, Split Squat |
| 21 – 23 | 8A – 8B | 8 | 7, 8, 9 | 6 | Sit-ups, Crunches, Pull-up (Bar), Plank, Bench Dip, Split Squat |
| 24 – 26 | 8B+ – 8C+ | 9 | 8, 9, 10 | 3 | Plank, Bench Dip, Split Squat |
| 27 | 9A | 10 | 9, 10 | 0 | *(empty → falls back to all 16)* |

Two things fall out of this table:

- Below index 5 the main pool holds **2–3 exercises** while a pattern asks for 4 or 8 — the
  sampler is forced into repeats (see [Step 4](#step-4--the-weighted-pick)).
- At index 27 (9A) the window is `{9, 10}` and **no exercise qualifies**, so the
  `if not all_e.exists()` fallback fires and the user gets the unfiltered 16-exercise pool.

---

## Step 4 — the weighted pick

`ExerciseSet.random_pick_exercises()` (`models.py:719`) is a weighted random walk.

### The weight

For exercise $e$, day strain $S \in \{$`strain_arms`, `strain_legs`, `strain_core`$\}$ and
plan type $T$:

$$
w(e) = S(e) + \begin{cases}
10 - \texttt{e2m}(e) & T = \texttt{'e'} \;\text{(endurance)}\\
\texttt{e2m}(e)      & T = \texttt{'m'} \;\text{(max strength)}\\
0                     & \text{otherwise}
\end{cases}
$$

with `e2m` = `endurance_to_maximum_strength` ∈ [0, 10]. Two consequences worth internalising:

- The strain term is **additive**, not multiplicative. An exercise with `strain_arms = 0` still
  has weight 8 on an arms day if it is a good endurance exercise — it can never be excluded,
  only made less likely.
- Both terms live on the same 0–10 scale, so **the endurance/strength fit counts exactly as
  much as the targeted body region**. Total weight ranges 0–20.

The normalising constant is $W = \sum_e w(e)$ over the candidate pool.

### The walk

```python
r_s = sorted(random.uniform(0, total) for _ in range(number_of_picks))
cumulative = 0
while True:
    for obj in qs.iterator():
        cumulative += getattr(obj, strain)
        cumulative += (10 - obj.e2m) if e_type == 'e' else obj.e2m if e_type == 'm' else 0
        if r_s[0] <= cumulative:
            res.append(obj); r_s.pop(0)
            if len(r_s) == 0:
                return res
```

Let $C_i = \sum_{j \le i} w(e_j)$ be the prefix sums in queryset order. The $n$ draws are
sorted, then matched against the prefix sums — but **each object can absorb at most one draw
per pass**. If two draws land inside the same object's interval, the second one is bumped
forward to the next object.

For $n = 1$ this is textbook roulette-wheel selection and the pick probability is exactly

$$P(e) = \frac{w(e)}{W}$$

For $n > 1$ it becomes **sampling without replacement**, which compresses the marginals toward
the uniform $n/N$. And once `cumulative` reaches $W$ at the end of a pass it is *never reset*,
so on a second pass every remaining draw is trivially satisfied and gets handed to the first
objects in queryset order — a deterministic round-robin, weights ignored. That is exactly what
happens whenever the pool is smaller than `number_of_exercises`.

---

## Step 5 — from points to reps

```python
for idx, e_points in enumerate(np):
    exercise = exercises[idx % len(exercises)]
    amount   = math.ceil(e_points / exercise.points())
    ExerciseElement.objects.create(exercise=exercise, exerciseSet=exercise_set,
                                   mode=exercise.e_type, amount=amount, order=idx)
```

`points()` is called **with no arguments** here, so neither the endurance/strength split nor the
strain split applies at this stage:

$$\texttt{points()} = 100 \times \texttt{intensity\_factor}
\qquad\Longrightarrow\qquad
\texttt{amount} = \left\lceil \frac{\text{share}}{100 \cdot \texttt{intensity\_factor}} \right\rceil$$

The `exercise_type` / `strain` arguments of `Exercise.points()` are only exercised by
`pattern_seed`'s warm-flag heuristic. `idx % len(exercises)` cycles the drawn exercises across
the slots, so with 8 exercises and 24 slots each one appears in exactly 3 rounds.

---

## Worked example

User: `bouldering_grade = 9` (**6A**), `climbing_grade = -1`, Monday `home`, Wednesday `gym`,
Friday `home`, rest `no`. Generating **Monday**.

| Step | Value |
|---|---|
| `calculate_points()` | `max(220000·ceil(100/28), 0) // 10` = **88 000** |
| `organize_week()` | `factor_decreaser = 0.2·(2 home + 1 gym) = 0.6` → `factor = max(0.8, 0.625)` = **0.8** |
| | `workout_plan = "0.8:e,_,+,_,m,_,_"` |
| Monday code | `e` → endurance |
| Day budget | `int(88000 · 0.8)` = **70 400** |
| Strain rotation | no previous plan → `last_strain = 'c'` → next = **`a` (arms)** |
| Set budgets | warm 35 200 · main 70 400 · cool 44 000 |

Main set:

| Step | Value |
|---|---|
| `current_state` | `max(9/28, -1/30)` = 0.3214 |
| `mid_intensity_factor` | `floor(3.214 + 0.5)` = **3** |
| window | `intensity_factor` strictly in (1, 5) → **{2, 3, 4}** |
| pool (5) | Squats (IF 4), Jumping-Jacks (3), Glute Bridge (2), Superman (4), Chair Squat (3) |
| weights (`strain_arms + (10 − e2m)`) | 7, 11, 8, 10, 9 → **W = 45** |
| ideal `P` | 15.6 %, 24.4 %, 17.8 %, 22.2 %, 20.0 % |
| pattern drawn | `1×8` × `1,1,1` → 8 exercises, 3 rounds, 24 slots |
| share per slot | `round(70400 / 24)` = **2 933** |

The pattern wants 8 exercises but the pool has 5 — pass 1 hands one draw to each of the five,
pass 2 wraps around to the first three. The weights barely matter:

| slot | exercise | share | `points()` | `amount` |
|---:|---|---:|---:|---:|
| 0 | Squats | 2 933 | 400 | `ceil(2933/400)` = 8 |
| 1 | Jumping-Jacks | 2 933 | 300 | 10 |
| 2 | Glute Bridge | 2 933 | 200 | 15 |
| 3 | Superman | 2 933 | 400 | 8 |
| 4 | Chair Squat | 2 933 | 300 | 10 |
| 5 | Squats *(wrapped)* | 2 933 | 400 | 8 |
| 6 | Jumping-Jacks *(wrapped)* | 2 933 | 300 | 10 |
| 7 | Glute Bridge *(wrapped)* | 2 933 | 200 | 15 |

…then slots 8–23 cycle the same eight picks twice more via `idx % len(exercises)`.

---

## Likelihood tables

Probabilities are the **ideal single-draw** value $P(e) = w(e)/W$, per body region (`a`/`l`/`c`)
crossed with plan type (`e` = endurance, `m` = max strength). `IF` = `intensity_factor`,
`e2m` = `endurance_to_maximum_strength`.

Read a column top to bottom: it sums to 100 %.

### Pool: `main` — 16 exercises

This is the pool **before** the intensity window is applied; it is what a 9A climber gets via
the empty-window fallback, and the superset every other grade draws from.

| pk | Exercise | IF | e2m | a / l / c | arms·e | arms·m | legs·e | legs·m | core·e | core·m |
|---:|---|---:|---:|:---:|---:|---:|---:|---:|---:|---:|
| 1 | Sit-ups | 7 | 8 | 0 / 1 / 10 | **1.50%** <br><sub>w=2</sub> | **6.11%** <br><sub>w=8</sub> | **1.88%** <br><sub>w=3</sub> | **5.70%** <br><sub>w=9</sub> | **7.59%** <br><sub>w=12</sub> | **11.54%** <br><sub>w=18</sub> |
| 2 | Lounches | 6 | 5 | 0 / 10 / 3 | **3.76%** <br><sub>w=5</sub> | **3.82%** <br><sub>w=5</sub> | **9.38%** <br><sub>w=15</sub> | **9.49%** <br><sub>w=15</sub> | **5.06%** <br><sub>w=8</sub> | **5.13%** <br><sub>w=8</sub> |
| 3 | Crunches | 7 | 7 | 0 / 2 / 10 | **2.26%** <br><sub>w=3</sub> | **5.34%** <br><sub>w=7</sub> | **3.12%** <br><sub>w=5</sub> | **5.70%** <br><sub>w=9</sub> | **8.23%** <br><sub>w=13</sub> | **10.90%** <br><sub>w=17</sub> |
| 4 | Squats | 4 | 4 | 1 / 10 / 2 | **5.26%** <br><sub>w=7</sub> | **3.82%** <br><sub>w=5</sub> | **10.00%** <br><sub>w=16</sub> | **8.86%** <br><sub>w=14</sub> | **5.06%** <br><sub>w=8</sub> | **3.85%** <br><sub>w=6</sub> |
| 5 | Jumping-Jacks | 3 | 1 | 2 / 5 / 1 | **8.27%** <br><sub>w=11</sub> | **2.29%** <br><sub>w=3</sub> | **8.75%** <br><sub>w=14</sub> | **3.80%** <br><sub>w=6</sub> | **6.33%** <br><sub>w=10</sub> | **1.28%** <br><sub>w=2</sub> |
| 6 | Pull-up (Bar) | 7 | 8 | 10 / 1 / 5 | **9.02%** <br><sub>w=12</sub> | **13.74%** <br><sub>w=18</sub> | **1.88%** <br><sub>w=3</sub> | **5.70%** <br><sub>w=9</sub> | **4.43%** <br><sub>w=7</sub> | **8.33%** <br><sub>w=13</sub> |
| 7 | Knee push-ups | 1 | 8 | 7 / 1 / 2 | **6.77%** <br><sub>w=9</sub> | **11.45%** <br><sub>w=15</sub> | **1.88%** <br><sub>w=3</sub> | **5.70%** <br><sub>w=9</sub> | **2.53%** <br><sub>w=4</sub> | **6.41%** <br><sub>w=10</sub> |
| 8 | Knees-up | 1 | 3 | 1 / 5 / 2 | **6.02%** <br><sub>w=8</sub> | **3.05%** <br><sub>w=4</sub> | **7.50%** <br><sub>w=12</sub> | **5.06%** <br><sub>w=8</sub> | **5.70%** <br><sub>w=9</sub> | **3.21%** <br><sub>w=5</sub> |
| 129 | Push-up | 6 | 6 | 9 / 1 / 4 | **9.77%** <br><sub>w=13</sub> | **11.45%** <br><sub>w=15</sub> | **3.12%** <br><sub>w=5</sub> | **4.43%** <br><sub>w=7</sub> | **5.06%** <br><sub>w=8</sub> | **6.41%** <br><sub>w=10</sub> |
| 130 | Plank | 8 | 2 | 4 / 2 / 10 | **9.02%** <br><sub>w=12</sub> | **4.58%** <br><sub>w=6</sub> | **6.25%** <br><sub>w=10</sub> | **2.53%** <br><sub>w=4</sub> | **11.39%** <br><sub>w=18</sub> | **7.69%** <br><sub>w=12</sub> |
| 131 | Bench Dip | 8 | 8 | 10 / 1 / 3 | **9.02%** <br><sub>w=12</sub> | **13.74%** <br><sub>w=18</sub> | **1.88%** <br><sub>w=3</sub> | **5.70%** <br><sub>w=9</sub> | **3.16%** <br><sub>w=5</sub> | **7.05%** <br><sub>w=11</sub> |
| 132 | Glute Bridge | 2 | 3 | 1 / 8 / 6 | **6.02%** <br><sub>w=8</sub> | **3.05%** <br><sub>w=4</sub> | **9.38%** <br><sub>w=15</sub> | **6.96%** <br><sub>w=11</sub> | **8.23%** <br><sub>w=13</sub> | **5.77%** <br><sub>w=9</sub> |
| 133 | Split Squat | 8 | 7 | 1 / 10 / 3 | **3.01%** <br><sub>w=4</sub> | **6.11%** <br><sub>w=8</sub> | **8.12%** <br><sub>w=13</sub> | **10.76%** <br><sub>w=17</sub> | **3.80%** <br><sub>w=6</sub> | **6.41%** <br><sub>w=10</sub> |
| 134 | Deep Squat | 5 | 4 | 2 / 9 / 4 | **6.02%** <br><sub>w=8</sub> | **4.58%** <br><sub>w=6</sub> | **9.38%** <br><sub>w=15</sub> | **8.23%** <br><sub>w=13</sub> | **6.33%** <br><sub>w=10</sub> | **5.13%** <br><sub>w=8</sub> |
| 135 | Superman | 4 | 3 | 3 / 4 / 9 | **7.52%** <br><sub>w=10</sub> | **4.58%** <br><sub>w=6</sub> | **6.88%** <br><sub>w=11</sub> | **4.43%** <br><sub>w=7</sub> | **10.13%** <br><sub>w=16</sub> | **7.69%** <br><sub>w=12</sub> |
| 136 | Chair Squat | 3 | 2 | 1 / 9 / 3 | **6.77%** <br><sub>w=9</sub> | **2.29%** <br><sub>w=3</sub> | **10.62%** <br><sub>w=17</sub> | **6.96%** <br><sub>w=11</sub> | **6.96%** <br><sub>w=11</sub> | **3.21%** <br><sub>w=5</sub> |
| | **Σ weight (W)** | | | | **133** | **131** | **160** | **158** | **158** | **156** |

### Pool: `warm` — 8 exercises *(fixture / current DB)*

| pk | Exercise | IF | e2m | a / l / c | arms·e | arms·m | legs·e | legs·m | core·e | core·m |
|---:|---|---:|---:|:---:|---:|---:|---:|---:|---:|---:|
| 4 | Squats | 4 | 4 | 1 / 10 / 2 | **10.00%** <br><sub>w=7</sub> | **10.87%** <br><sub>w=5</sub> | **15.53%** <br><sub>w=16</sub> | **17.72%** <br><sub>w=14</sub> | **9.88%** <br><sub>w=8</sub> | **10.53%** <br><sub>w=6</sub> |
| 5 | Jumping-Jacks | 3 | 1 | 2 / 5 / 1 | **15.71%** <br><sub>w=11</sub> | **6.52%** <br><sub>w=3</sub> | **13.59%** <br><sub>w=14</sub> | **7.59%** <br><sub>w=6</sub> | **12.35%** <br><sub>w=10</sub> | **3.51%** <br><sub>w=2</sub> |
| 7 | Knee push-ups | 1 | 8 | 7 / 1 / 2 | **12.86%** <br><sub>w=9</sub> | **32.61%** <br><sub>w=15</sub> | **2.91%** <br><sub>w=3</sub> | **11.39%** <br><sub>w=9</sub> | **4.94%** <br><sub>w=4</sub> | **17.54%** <br><sub>w=10</sub> |
| 8 | Knees-up | 1 | 3 | 1 / 5 / 2 | **11.43%** <br><sub>w=8</sub> | **8.70%** <br><sub>w=4</sub> | **11.65%** <br><sub>w=12</sub> | **10.13%** <br><sub>w=8</sub> | **11.11%** <br><sub>w=9</sub> | **8.77%** <br><sub>w=5</sub> |
| 132 | Glute Bridge | 2 | 3 | 1 / 8 / 6 | **11.43%** <br><sub>w=8</sub> | **8.70%** <br><sub>w=4</sub> | **14.56%** <br><sub>w=15</sub> | **13.92%** <br><sub>w=11</sub> | **16.05%** <br><sub>w=13</sub> | **15.79%** <br><sub>w=9</sub> |
| 134 | Deep Squat | 5 | 4 | 2 / 9 / 4 | **11.43%** <br><sub>w=8</sub> | **13.04%** <br><sub>w=6</sub> | **14.56%** <br><sub>w=15</sub> | **16.46%** <br><sub>w=13</sub> | **12.35%** <br><sub>w=10</sub> | **14.04%** <br><sub>w=8</sub> |
| 135 | Superman | 4 | 3 | 3 / 4 / 9 | **14.29%** <br><sub>w=10</sub> | **13.04%** <br><sub>w=6</sub> | **10.68%** <br><sub>w=11</sub> | **8.86%** <br><sub>w=7</sub> | **19.75%** <br><sub>w=16</sub> | **21.05%** <br><sub>w=12</sub> |
| 136 | Chair Squat | 3 | 2 | 1 / 9 / 3 | **12.86%** <br><sub>w=9</sub> | **6.52%** <br><sub>w=3</sub> | **16.50%** <br><sub>w=17</sub> | **13.92%** <br><sub>w=11</sub> | **13.58%** <br><sub>w=11</sub> | **8.77%** <br><sub>w=5</sub> |
| | **Σ weight (W)** | | | | **70** | **46** | **103** | **79** | **81** | **57** |

### Pool: `warm` — 28 exercises *(after a re-seed)*

`pattern_seed.fill_pattern()` recomputes the flag as

```python
ex.warm = (ex.points(exercise_type='maximum_strength') < 300 and ex.points('endurance') < 400)
```

which admits all 20 stretches on top of the fixture's 8, because a stretch has
`intensity_factor = 1` → 100 raw points → 0 max-strength points and 100 endurance points.

| pk | Exercise | IF | e2m | a / l / c | arms·e | arms·m | legs·e | legs·m | core·e | core·m |
|---:|---|---:|---:|:---:|---:|---:|---:|---:|---:|---:|
| 4 | Squats | 4 | 4 | 1 / 10 / 2 | **2.22%** <br><sub>w=7</sub> | **5.43%** <br><sub>w=5</sub> | **4.27%** <br><sub>w=16</sub> | **9.27%** <br><sub>w=14</sub> | **2.22%** <br><sub>w=8</sub> | **4.41%** <br><sub>w=6</sub> |
| 5 | Jumping-Jacks | 3 | 1 | 2 / 5 / 1 | **3.48%** <br><sub>w=11</sub> | **3.26%** <br><sub>w=3</sub> | **3.73%** <br><sub>w=14</sub> | **3.97%** <br><sub>w=6</sub> | **2.78%** <br><sub>w=10</sub> | **1.47%** <br><sub>w=2</sub> |
| 7 | Knee push-ups | 1 | 8 | 7 / 1 / 2 | **2.85%** <br><sub>w=9</sub> | **16.30%** <br><sub>w=15</sub> | **0.80%** <br><sub>w=3</sub> | **5.96%** <br><sub>w=9</sub> | **1.11%** <br><sub>w=4</sub> | **7.35%** <br><sub>w=10</sub> |
| 8 | Knees-up | 1 | 3 | 1 / 5 / 2 | **2.53%** <br><sub>w=8</sub> | **4.35%** <br><sub>w=4</sub> | **3.20%** <br><sub>w=12</sub> | **5.30%** <br><sub>w=8</sub> | **2.50%** <br><sub>w=9</sub> | **3.68%** <br><sub>w=5</sub> |
| 109 | Neck Side Stretch | 1 | 0 | 1 / 4 / 8 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **3.73%** <br><sub>w=14</sub> | **2.65%** <br><sub>w=4</sub> | **5.00%** <br><sub>w=18</sub> | **5.88%** <br><sub>w=8</sub> |
| 110 | Upper Trapezius Stretch | 1 | 0 | 7 / 1 / 3 | **5.38%** <br><sub>w=17</sub> | **7.61%** <br><sub>w=7</sub> | **2.93%** <br><sub>w=11</sub> | **0.66%** <br><sub>w=1</sub> | **3.61%** <br><sub>w=13</sub> | **2.21%** <br><sub>w=3</sub> |
| 111 | Chest Doorway Stretch | 1 | 0 | 4 / 1 / 7 | **4.43%** <br><sub>w=14</sub> | **4.35%** <br><sub>w=4</sub> | **2.93%** <br><sub>w=11</sub> | **0.66%** <br><sub>w=1</sub> | **4.72%** <br><sub>w=17</sub> | **5.15%** <br><sub>w=7</sub> |
| 112 | Shoulder Cross-Body Stretch | 1 | 0 | 7 / 1 / 2 | **5.38%** <br><sub>w=17</sub> | **7.61%** <br><sub>w=7</sub> | **2.93%** <br><sub>w=11</sub> | **0.66%** <br><sub>w=1</sub> | **3.33%** <br><sub>w=12</sub> | **1.47%** <br><sub>w=2</sub> |
| 113 | Triceps Overhead Stretch | 1 | 0 | 7 / 1 / 1 | **5.38%** <br><sub>w=17</sub> | **7.61%** <br><sub>w=7</sub> | **2.93%** <br><sub>w=11</sub> | **0.66%** <br><sub>w=1</sub> | **3.06%** <br><sub>w=11</sub> | **0.74%** <br><sub>w=1</sub> |
| 114 | Cat-Cow Stretch | 1 | 0 | 2 / 1 / 8 | **3.80%** <br><sub>w=12</sub> | **2.17%** <br><sub>w=2</sub> | **2.93%** <br><sub>w=11</sub> | **0.66%** <br><sub>w=1</sub> | **5.00%** <br><sub>w=18</sub> | **5.88%** <br><sub>w=8</sub> |
| 115 | Child’s Pose | 1 | 0 | 3 / 1 / 1 | **4.11%** <br><sub>w=13</sub> | **3.26%** <br><sub>w=3</sub> | **2.93%** <br><sub>w=11</sub> | **0.66%** <br><sub>w=1</sub> | **3.06%** <br><sub>w=11</sub> | **0.74%** <br><sub>w=1</sub> |
| 116 | Standing Side Stretch | 1 | 0 | 2 / 8 / 1 | **3.80%** <br><sub>w=12</sub> | **2.17%** <br><sub>w=2</sub> | **4.80%** <br><sub>w=18</sub> | **5.30%** <br><sub>w=8</sub> | **3.06%** <br><sub>w=11</sub> | **0.74%** <br><sub>w=1</sub> |
| 117 | Seated Spinal Twist | 1 | 0 | 1 / 1 / 8 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **2.93%** <br><sub>w=11</sub> | **0.66%** <br><sub>w=1</sub> | **5.00%** <br><sub>w=18</sub> | **5.88%** <br><sub>w=8</sub> |
| 118 | Cobra Stretch | 1 | 0 | 1 / 2 / 8 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **3.20%** <br><sub>w=12</sub> | **1.32%** <br><sub>w=2</sub> | **5.00%** <br><sub>w=18</sub> | **5.88%** <br><sub>w=8</sub> |
| 119 | Hip Flexor Lunge Stretch | 1 | 0 | 1 / 1 / 8 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **2.93%** <br><sub>w=11</sub> | **0.66%** <br><sub>w=1</sub> | **5.00%** <br><sub>w=18</sub> | **5.88%** <br><sub>w=8</sub> |
| 120 | Glute / Figure-4 Stretch | 1 | 0 | 1 / 8 / 4 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **4.80%** <br><sub>w=18</sub> | **5.30%** <br><sub>w=8</sub> | **3.89%** <br><sub>w=14</sub> | **2.94%** <br><sub>w=4</sub> |
| 121 | Butterfly Stretch | 1 | 0 | 1 / 8 / 1 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **4.80%** <br><sub>w=18</sub> | **5.30%** <br><sub>w=8</sub> | **3.06%** <br><sub>w=11</sub> | **0.74%** <br><sub>w=1</sub> |
| 122 | Hamstring Forward Fold | 1 | 0 | 1 / 1 / 8 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **2.93%** <br><sub>w=11</sub> | **0.66%** <br><sub>w=1</sub> | **5.00%** <br><sub>w=18</sub> | **5.88%** <br><sub>w=8</sub> |
| 123 | Single-Leg Hamstring Stretch | 1 | 0 | 1 / 8 / 1 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **4.80%** <br><sub>w=18</sub> | **5.30%** <br><sub>w=8</sub> | **3.06%** <br><sub>w=11</sub> | **0.74%** <br><sub>w=1</sub> |
| 124 | Quadriceps Stretch | 1 | 0 | 1 / 7 / 1 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **4.53%** <br><sub>w=17</sub> | **4.64%** <br><sub>w=7</sub> | **3.06%** <br><sub>w=11</sub> | **0.74%** <br><sub>w=1</sub> |
| 125 | IT-Band Stretch | 1 | 0 | 1 / 4 / 6 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **3.73%** <br><sub>w=14</sub> | **2.65%** <br><sub>w=4</sub> | **4.44%** <br><sub>w=16</sub> | **4.41%** <br><sub>w=6</sub> |
| 126 | Calf Stretch (Wall) | 1 | 0 | 1 / 6 / 1 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **4.27%** <br><sub>w=16</sub> | **3.97%** <br><sub>w=6</sub> | **3.06%** <br><sub>w=11</sub> | **0.74%** <br><sub>w=1</sub> |
| 127 | Ankle Mobility Stretch | 1 | 0 | 2 / 1 / 1 | **3.80%** <br><sub>w=12</sub> | **2.17%** <br><sub>w=2</sub> | **2.93%** <br><sub>w=11</sub> | **0.66%** <br><sub>w=1</sub> | **3.06%** <br><sub>w=11</sub> | **0.74%** <br><sub>w=1</sub> |
| 128 | Wrist & Forearm Stretch | 1 | 0 | 1 / 7 / 1 | **3.48%** <br><sub>w=11</sub> | **1.09%** <br><sub>w=1</sub> | **4.53%** <br><sub>w=17</sub> | **4.64%** <br><sub>w=7</sub> | **3.06%** <br><sub>w=11</sub> | **0.74%** <br><sub>w=1</sub> |
| 132 | Glute Bridge | 2 | 3 | 1 / 8 / 6 | **2.53%** <br><sub>w=8</sub> | **4.35%** <br><sub>w=4</sub> | **4.00%** <br><sub>w=15</sub> | **7.28%** <br><sub>w=11</sub> | **3.61%** <br><sub>w=13</sub> | **6.62%** <br><sub>w=9</sub> |
| 134 | Deep Squat | 5 | 4 | 2 / 9 / 4 | **2.53%** <br><sub>w=8</sub> | **6.52%** <br><sub>w=6</sub> | **4.00%** <br><sub>w=15</sub> | **8.61%** <br><sub>w=13</sub> | **2.78%** <br><sub>w=10</sub> | **5.88%** <br><sub>w=8</sub> |
| 135 | Superman | 4 | 3 | 3 / 4 / 9 | **3.16%** <br><sub>w=10</sub> | **6.52%** <br><sub>w=6</sub> | **2.93%** <br><sub>w=11</sub> | **4.64%** <br><sub>w=7</sub> | **4.44%** <br><sub>w=16</sub> | **8.82%** <br><sub>w=12</sub> |
| 136 | Chair Squat | 3 | 2 | 1 / 9 / 3 | **2.85%** <br><sub>w=9</sub> | **3.26%** <br><sub>w=3</sub> | **4.53%** <br><sub>w=17</sub> | **7.28%** <br><sub>w=11</sub> | **3.06%** <br><sub>w=11</sub> | **3.68%** <br><sub>w=5</sub> |
| | **Σ weight (W)** | | | | **316** | **92** | **375** | **151** | **360** | **136** |

### Pool: `cool` — 20 exercises

`Exercise.json` flags the 20 stretches `cool = True`, and that is what `db.sqlite3` holds today.
Every one has `intensity_factor = 1` and `e2m = 0`, so under endurance (`T = 'e'`) they all
carry a flat `+10` bonus and the ranking is driven purely by the strain column — while under max
strength (`T = 'm'`) the bonus is `0` and the strain value *is* the whole weight, which is why
the `·m` columns spread so much wider. See [Findings](#findings) — re-running `pattern_seed`
empties this pool.

| pk | Exercise | IF | e2m | a / l / c | arms·e | arms·m | legs·e | legs·m | core·e | core·m |
|---:|---|---:|---:|:---:|---:|---:|---:|---:|---:|---:|
| 109 | Neck Side Stretch | 1 | 0 | 1 / 4 / 8 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **5.15%** <br><sub>w=14</sub> | **5.56%** <br><sub>w=4</sub> | **6.45%** <br><sub>w=18</sub> | **10.13%** <br><sub>w=8</sub> |
| 110 | Upper Trapezius Stretch | 1 | 0 | 7 / 1 / 3 | **6.91%** <br><sub>w=17</sub> | **15.22%** <br><sub>w=7</sub> | **4.04%** <br><sub>w=11</sub> | **1.39%** <br><sub>w=1</sub> | **4.66%** <br><sub>w=13</sub> | **3.80%** <br><sub>w=3</sub> |
| 111 | Chest Doorway Stretch | 1 | 0 | 4 / 1 / 7 | **5.69%** <br><sub>w=14</sub> | **8.70%** <br><sub>w=4</sub> | **4.04%** <br><sub>w=11</sub> | **1.39%** <br><sub>w=1</sub> | **6.09%** <br><sub>w=17</sub> | **8.86%** <br><sub>w=7</sub> |
| 112 | Shoulder Cross-Body Stretch | 1 | 0 | 7 / 1 / 2 | **6.91%** <br><sub>w=17</sub> | **15.22%** <br><sub>w=7</sub> | **4.04%** <br><sub>w=11</sub> | **1.39%** <br><sub>w=1</sub> | **4.30%** <br><sub>w=12</sub> | **2.53%** <br><sub>w=2</sub> |
| 113 | Triceps Overhead Stretch | 1 | 0 | 7 / 1 / 1 | **6.91%** <br><sub>w=17</sub> | **15.22%** <br><sub>w=7</sub> | **4.04%** <br><sub>w=11</sub> | **1.39%** <br><sub>w=1</sub> | **3.94%** <br><sub>w=11</sub> | **1.27%** <br><sub>w=1</sub> |
| 114 | Cat-Cow Stretch | 1 | 0 | 2 / 1 / 8 | **4.88%** <br><sub>w=12</sub> | **4.35%** <br><sub>w=2</sub> | **4.04%** <br><sub>w=11</sub> | **1.39%** <br><sub>w=1</sub> | **6.45%** <br><sub>w=18</sub> | **10.13%** <br><sub>w=8</sub> |
| 115 | Child’s Pose | 1 | 0 | 3 / 1 / 1 | **5.28%** <br><sub>w=13</sub> | **6.52%** <br><sub>w=3</sub> | **4.04%** <br><sub>w=11</sub> | **1.39%** <br><sub>w=1</sub> | **3.94%** <br><sub>w=11</sub> | **1.27%** <br><sub>w=1</sub> |
| 116 | Standing Side Stretch | 1 | 0 | 2 / 8 / 1 | **4.88%** <br><sub>w=12</sub> | **4.35%** <br><sub>w=2</sub> | **6.62%** <br><sub>w=18</sub> | **11.11%** <br><sub>w=8</sub> | **3.94%** <br><sub>w=11</sub> | **1.27%** <br><sub>w=1</sub> |
| 117 | Seated Spinal Twist | 1 | 0 | 1 / 1 / 8 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **4.04%** <br><sub>w=11</sub> | **1.39%** <br><sub>w=1</sub> | **6.45%** <br><sub>w=18</sub> | **10.13%** <br><sub>w=8</sub> |
| 118 | Cobra Stretch | 1 | 0 | 1 / 2 / 8 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **4.41%** <br><sub>w=12</sub> | **2.78%** <br><sub>w=2</sub> | **6.45%** <br><sub>w=18</sub> | **10.13%** <br><sub>w=8</sub> |
| 119 | Hip Flexor Lunge Stretch | 1 | 0 | 1 / 1 / 8 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **4.04%** <br><sub>w=11</sub> | **1.39%** <br><sub>w=1</sub> | **6.45%** <br><sub>w=18</sub> | **10.13%** <br><sub>w=8</sub> |
| 120 | Glute / Figure-4 Stretch | 1 | 0 | 1 / 8 / 4 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **6.62%** <br><sub>w=18</sub> | **11.11%** <br><sub>w=8</sub> | **5.02%** <br><sub>w=14</sub> | **5.06%** <br><sub>w=4</sub> |
| 121 | Butterfly Stretch | 1 | 0 | 1 / 8 / 1 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **6.62%** <br><sub>w=18</sub> | **11.11%** <br><sub>w=8</sub> | **3.94%** <br><sub>w=11</sub> | **1.27%** <br><sub>w=1</sub> |
| 122 | Hamstring Forward Fold | 1 | 0 | 1 / 1 / 8 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **4.04%** <br><sub>w=11</sub> | **1.39%** <br><sub>w=1</sub> | **6.45%** <br><sub>w=18</sub> | **10.13%** <br><sub>w=8</sub> |
| 123 | Single-Leg Hamstring Stretch | 1 | 0 | 1 / 8 / 1 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **6.62%** <br><sub>w=18</sub> | **11.11%** <br><sub>w=8</sub> | **3.94%** <br><sub>w=11</sub> | **1.27%** <br><sub>w=1</sub> |
| 124 | Quadriceps Stretch | 1 | 0 | 1 / 7 / 1 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **6.25%** <br><sub>w=17</sub> | **9.72%** <br><sub>w=7</sub> | **3.94%** <br><sub>w=11</sub> | **1.27%** <br><sub>w=1</sub> |
| 125 | IT-Band Stretch | 1 | 0 | 1 / 4 / 6 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **5.15%** <br><sub>w=14</sub> | **5.56%** <br><sub>w=4</sub> | **5.73%** <br><sub>w=16</sub> | **7.59%** <br><sub>w=6</sub> |
| 126 | Calf Stretch (Wall) | 1 | 0 | 1 / 6 / 1 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **5.88%** <br><sub>w=16</sub> | **8.33%** <br><sub>w=6</sub> | **3.94%** <br><sub>w=11</sub> | **1.27%** <br><sub>w=1</sub> |
| 127 | Ankle Mobility Stretch | 1 | 0 | 2 / 1 / 1 | **4.88%** <br><sub>w=12</sub> | **4.35%** <br><sub>w=2</sub> | **4.04%** <br><sub>w=11</sub> | **1.39%** <br><sub>w=1</sub> | **3.94%** <br><sub>w=11</sub> | **1.27%** <br><sub>w=1</sub> |
| 128 | Wrist & Forearm Stretch | 1 | 0 | 1 / 7 / 1 | **4.47%** <br><sub>w=11</sub> | **2.17%** <br><sub>w=1</sub> | **6.25%** <br><sub>w=17</sub> | **9.72%** <br><sub>w=7</sub> | **3.94%** <br><sub>w=11</sub> | **1.27%** <br><sub>w=1</sub> |
| | **Σ weight (W)** | | | | **246** | **46** | **272** | **72** | **279** | **79** |

---

## What the sampler actually delivers

The table above gives the per-draw ideal. Because a set draws `number_of_exercises` at once
*without replacement*, the realised marginals are pulled toward uniform. Measured over 120 000
simulated sets (patterns drawn uniformly, exactly as `create_new` does), this is the probability
that an exercise **appears at all** in a given set:

### `main` pool, 16 exercises, pattern draws 8 / 8 / 4

| Exercise | arms·e | arms·m | legs·e | legs·m | core·e | core·m |
|---|---:|---:|---:|---:|---:|---:|
| Sit-ups | 21% | 36% | 33% | 41% | 51% | 58% |
| Lounches | 24% | 28% | 52% | 52% | 38% | 43% |
| Crunches | 17% | 34% | 31% | 43% | 48% | 59% |
| Squats | 31% | 28% | 53% | 52% | 39% | 40% |
| Jumping-Jacks | 46% | 18% | 55% | 36% | 41% | 19% |
| Pull-up (Bar) | 53% | 62% | 29% | 38% | 33% | 45% |
| Knee push-ups | 48% | 66% | 18% | 38% | 22% | 44% |
| Knees-up | 44% | 43% | 42% | 35% | 34% | 29% |
| Push-up | 56% | 62% | 27% | 31% | 34% | 39% |
| Plank | 57% | 46% | 37% | 20% | 58% | 46% |
| Bench Dip | 58% | 68% | 19% | 34% | 36% | 46% |
| Glute Bridge | 49% | 44% | 49% | 42% | 49% | 41% |
| Split Squat | 32% | 44% | 51% | 57% | 34% | 42% |
| Deep Squat | 39% | 36% | 56% | 55% | 40% | 37% |
| Superman | 45% | 33% | 51% | 41% | 55% | 46% |
| Chair Squat | 45% | 20% | 61% | 46% | 50% | 30% |

### `warm` pool, 8 exercises *(current DB)*, pattern draws 9 / 4 / 6 / 4

The 9-exercise pattern asks for more exercises than the pool holds, so a third of all warm-ups
are the deterministic round-robin — which is why every number in the `9`-share of this table is
pinned high:

| Exercise | arms·e | arms·m | legs·e | legs·m | core·e | core·m |
|---|---:|---:|---:|---:|---:|---:|
| Squats | 65% | 61% | 77% | 78% | 69% | 67% |
| Jumping-Jacks | 71% | 51% | 72% | 61% | 67% | 45% |
| Knee push-ups | 69% | 89% | 46% | 62% | 48% | 70% |
| Knees-up | 66% | 77% | 58% | 59% | 56% | 60% |
| Glute Bridge | 65% | 68% | 67% | 67% | 69% | 71% |
| Deep Squat | 64% | 71% | 71% | 74% | 68% | 72% |
| Superman | 70% | 70% | 66% | 64% | 80% | 83% |
| Chair Squat | 70% | 58% | 75% | 70% | 77% | 72% |

### `warm` pool, 28 exercises *(after a re-seed)*, pattern draws 9 / 4 / 6 / 4

| Exercise | arms·e | arms·m | legs·e | legs·m | core·e | core·m |
|---|---:|---:|---:|---:|---:|---:|
| Squats | 13% | 30% | 24% | 47% | 14% | 27% |
| Jumping-Jacks | 19% | 21% | 22% | 30% | 16% | 11% |
| Knee push-ups | 17% | 63% | 7% | 33% | 7% | 35% |
| Knees-up | 15% | 42% | 17% | 31% | 14% | 25% |
| Neck Side Stretch | 19% | 18% | 21% | 19% | 26% | 32% |
| Upper Trapezius Stretch | 28% | 38% | 18% | 6% | 22% | 17% |
| Chest Doorway Stretch | 26% | 29% | 17% | 4% | 26% | 27% |
| Shoulder Cross-Body Stretch | 30% | 39% | 17% | 4% | 21% | 12% |
| Triceps Overhead Stretch | 30% | 42% | 17% | 4% | 18% | 5% |
| Cat-Cow Stretch | 24% | 21% | 17% | 4% | 27% | 29% |
| Child’s Pose | 24% | 20% | 17% | 4% | 19% | 8% |
| Standing Side Stretch | 22% | 14% | 25% | 26% | 18% | 5% |
| Seated Spinal Twist | 20% | 7% | 18% | 7% | 27% | 29% |
| Cobra Stretch | 20% | 7% | 19% | 8% | 28% | 32% |
| Hip Flexor Lunge Stretch | 20% | 6% | 17% | 4% | 29% | 33% |
| Glute / Figure-4 Stretch | 20% | 6% | 25% | 27% | 24% | 21% |
| Butterfly Stretch | 20% | 6% | 27% | 29% | 19% | 7% |
| Hamstring Forward Fold | 20% | 6% | 19% | 8% | 27% | 29% |
| Single-Leg Hamstring Stretch | 20% | 6% | 26% | 27% | 20% | 9% |
| Quadriceps Stretch | 20% | 6% | 26% | 26% | 18% | 5% |
| IT-Band Stretch | 20% | 6% | 22% | 18% | 24% | 23% |
| Calf Stretch (Wall) | 20% | 6% | 24% | 22% | 19% | 7% |
| Ankle Mobility Stretch | 22% | 12% | 18% | 6% | 18% | 4% |
| Wrist & Forearm Stretch | 20% | 7% | 24% | 24% | 18% | 4% |
| Glute Bridge | 16% | 22% | 23% | 36% | 20% | 32% |
| Deep Squat | 15% | 33% | 23% | 44% | 17% | 33% |
| Superman | 18% | 36% | 18% | 33% | 24% | 44% |
| Chair Squat | 17% | 23% | 25% | 39% | 19% | 29% |

### Size of the distortion

Comparing the realised *share of picks* against the ideal $w/W$ on the 28-exercise warm pool
(legs · endurance):

| draws per set | max deviation from ideal share |
|---:|---:|
| 4 | 0.25 pp |
| 6 | 0.39 pp |
| 8 | 0.50 pp |
| 9 | 0.57 pp |

Small for a 28-exercise pool. It gets severe as the pool shrinks — on the 16-exercise `main`
pool with 8 draws, Sit-ups' core·max-strength share falls from an ideal 11.5 % to 8.8 % while
Jumping-Jacks rises from 1.3 % to 3.1 %. On a 2-exercise beginner pool with 8 draws the outcome
is fully deterministic and the weights have no effect whatsoever.

---

## Findings

Things that surfaced while tracing this and are worth a decision, not just a note.

**1. Re-running `pattern_seed` today would make cooldown sets impossible.**
`fill_pattern()` runs `ex.cool = False` on every exercise unconditionally. Until commit
`db58f23` a second loop — the one that built the stretches from the now-deleted
`utils/strtchings.py` — set `ex.cool = True` back on all 20 of them. That loop was removed when
the stretches moved into `Exercise.json`; the blanket reset was left behind. So a fresh
`./manage.py pattern_seed` now ends with:

```
Exercise.objects.filter(cool=True).count()  ->  0
Exercise.objects.filter(warm=True).count()  -> 28   # the heuristic admits every stretch
```

`create_new(..., 'cool')` filters on `cool=True`, gets nothing, hits the fallback which *also*
filters on `cool=True`, still gets nothing, and raises
`ValueError("No exercise available for a 'cool' set - seed the Exercise table.")` — which aborts
the whole `new_set()` call, so the day gets no sets at all.

The checked-in `db.sqlite3` was seeded before that commit and still holds the fixture's own
flags (`cool` 20, `warm` 8, `main` 16). **The cooldown tables below describe the working DB; a
re-seed breaks it.** The one-line fix is to drop the `ex.cool = False` line and let the fixture's
`cool` column stand.

**2. The pattern lists are named backwards, and one pattern is written twice.** In
`pattern_seed.py`, `warm_cool_patern` is saved with `main=True, warm=False, cool=False` and
`main_patern` with `warm=True, cool=True, main=False`. The behaviour may well be intended — the
"main" list does produce the longer 24–32 slot sets — but the names say the opposite of what the
code does. Separately, `("1,1,1,1", "2,2,3,4,4")` is listed in *both*, and `unique_together`
collapses it to one row whose flags come from whichever list is written second. Result: 7
patterns instead of 8, and the main pool has 3 rather than 4.

**3. The cooldown budget ignores the user.** `MAX_POINTS // 5` = 44 000 is hard-coded, which
happens to equal the *entire* main-set budget of a grade-2–4 boulderer and about a fifth of a
9A's. Warm-up and main both scale; cooldown does not.

**4. Below boulder index 5 the main pool is 2–3 exercises** against a pattern asking for 4 or 8.
Every set degenerates to the same round-robin and the weighting is inert. Widening the window
(it was `± 3` before the current uncommitted change to `± 2`) or flagging more low-`IF`
exercises `main=True` would fix it.

**5. `cumulative` is not reset between passes** in `random_pick_exercises`. Deliberate or not,
it is what makes the small-pool case deterministic rather than re-rolling. Worth a comment
either way.

**6. `outdoor` days never produce a workout.** `organize_week()` only scans `my_week` for
`'gym'` and `'home'`; `'outdoor'` matches neither, so those slots keep their initial `'_'` and
`plan_day()` returns `None`. An outdoor day is indistinguishable from "No time!" — it does not
even shift the alternating `+`/`-` gym rhythm or the factor decay.

**7. A user who declines both grades gets empty sets.** With `bouldering_grade == -1` and
`climbing_grade == -1`, `calculate_points()` yields `workout_points = 0`. Because `plan_day()`
guards with `if not self.workout_points`, it recalculates 0 on every call, all normalized shares
are 0, and every `ExerciseElement` is written with `amount = ceil(0 / points()) = 0`. The set
structure exists but prescribes nothing.

**8. Several stretch `strain_*` values look mis-assigned**, and because strain is the *only*
thing that varies among the 20 stretches (they all share `IF = 1`, `e2m = 0`), a wrong column
directly mis-routes that stretch to the wrong training day:

| pk | Exercise | `arms / legs / core` in the fixture | targets, anatomically |
|---:|---|:---:|---|
| 119 | Hip Flexor Lunge Stretch | 1 / **1** / **8** | hip flexor → legs, not core |
| 122 | Hamstring Forward Fold | 1 / **1** / **8** | hamstrings → legs, not core |
| 128 | Wrist & Forearm Stretch | 1 / **7** / 1 | forearm → arms, not legs |
| 127 | Ankle Mobility Stretch | **2** / 1 / 1 | ankle → legs; arms is the top value |
| 116 | Standing Side Stretch | 2 / **8** / 1 | lateral trunk → core, not legs |
| 109 | Neck Side Stretch | 1 / **4** / 8 | neck → arms/shoulders; legs should be ~0 |

In the cooldown pool on a legs · max-strength day this makes "Wrist & Forearm Stretch" draw at
**9.7 %** — tied with Quadriceps Stretch, and seven times more likely than "Hip Flexor Lunge
Stretch" at **1.4 %**, which is exactly backwards. Worth a pass over the 20 stretch rows before
trusting the cooldown numbers above.

**9. `CLAUDE.md` is stale on two points.** It describes
`main_app/management/commands/utils/strtchings.py` as the authored source for the 20 stretches —
that file no longer exists, and the stretches now live in `Exercise.json` (pks 109–128). It also
says `fill_pattern()` recomputes `warm`/`cool`/`main`; `main` is left untouched. And the fixture
holds 36 rows, not 28.
