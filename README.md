# BoulderadoTrainer

A web app that creates personal training plans for climbing and bouldering. You enter your grades, your equipment and
the days on which you have time, and the app plans your workouts.

## Features

- **Calendar** with the workouts of this week and the next: warmup, main part and cooldown, with exercises that fit your
  grade and your equipment
- **Climbing days** in the gym or outdoors get a climbing exercise, such as climbing a pyramid of grades
- **Guided workouts** with timer, pictures and descriptions; an unfinished workout can be resumed
- **Run now**: a spontaneous workout with your choice of intensity, focus and type
- **Adapts to you**: rate your workouts, and the next ones get more or fewer rounds
- **Statistics** of your finished workouts
- English and German

Built with Django 6, [SimpleDomControl](https://github.com/StarmanMartin/SimpleDomControl) (SDC) and Bootstrap.

## Development

You need Python 3.13 or newer, [Poetry](https://python-poetry.org/), Node.js 22 and Yarn 1.

```bash
cp .env.example .env             # development settings
poetry install --no-root
yarn install

poetry run ./manage.py sdc_update_links   # links templates and SDC files into Assets/
poetry run ./manage.py migrate
poetry run ./manage.py pattern_seed       # exercises and workout patterns
poetry run ./manage.py test_seed          # test gyms and an admin; only for development
```

`test_seed` creates the admin `admin@example.com` with the password `1234qweR!`. Never run it on a public server.

Start the server and the frontend build in two terminals, then open <http://localhost:3000>:

```bash
poetry run ./manage.py runserver   # port 8000
yarn develop                       # port 3000, rebuilds and reloads after changes
```

### Tests

```bash
poetry run ./manage.py test main_app
yarn sdc_test   # needs Assets/.sdc_python_env, created by ./manage.py sdc_init
```

### Exercises

The exercises are in `main_app/fixtures/`. To change them, edit them in the admin (`/admin/`) and export them with
`./manage.py create_exercise_seed`. `pattern_seed` loads them and overwrites changes that were not exported.

### Translations

The German texts are in `locale/de/LC_MESSAGES/`. Run `./manage.py compilemessages` after a change and commit the
`.mo` files, too.

## Deployment

`Dockerfile.p2d` and `docker-compose.p2d.yml` are made for Push2Deploy, e.g. with [Dokploy](https://dokploy.com/). The
app container runs nginx and daphne on port 4000, Redis is a separate service. The database (SQLite) and the images are
kept in volumes.

| Variable | |
| --- | --- |
| `ALLOWED_HOST` | required: URL of the site, e.g. `https://boulder.example.org`; several are separated by commas |
| `SECRET_KEY` | required: `python -c "import secrets; print(secrets.token_urlsafe(64))"` |
| `EMAIL_HOST_PASSWORD` | password of the mail server; without it no e-mails are sent |
| `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD` | creates the first admin |
| `LOAD_EXERCISES` | `0` keeps the exercises in the database; by default every start loads those of the repository |

To run it with Docker Compose, set the variables in `.env`:

```bash
docker compose -f docker-compose.p2d.yml up -d --build
docker compose -f docker-compose.p2d.yml port app 4000   # shows the port on this computer
```

The site needs https, which the proxy in front of it provides (Traefik with Dokploy). For a test without https, use an
`http://` URL in `ALLOWED_HOST`.

A new database has no gyms, but the registration needs at least one: add it in the admin.

The mail server and the sender address are set in `BoulderadoTrainer/settings.py`.

## More documentation

- [CLAUDE.md](CLAUDE.md): architecture and conventions
- [docs/](docs): how workouts are generated, and the database (partly outdated)

## License

[GNU General Public License v3.0](LICENSE)
