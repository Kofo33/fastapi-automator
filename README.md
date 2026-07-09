# FastAPI Project Automator

Scaffolds a new FastAPI project with the standard folder layout (modeled on the Redtech Monitoring System structure) so you never have to create the boilerplate by hand.

## Install (recommended)

Installs a `create-fastapi-project` command available from any directory:

```bash
brew install pipx && pipx ensurepath   # one-time, if pipx isn't installed
pipx install "/Users/mac/Documents/Personal Projects/Automator"
```

Then, from anywhere:

```bash
create-fastapi-project payment_service --path ~/Documents/Projects
```

After editing the templates in `fastapi_automator/cli.py`, refresh the installed command with `pipx reinstall fastapi-automator`. To use it on another machine, push this folder to GitHub and `pipx install git+<repo-url>`.

## Usage

```bash
create-fastapi-project <project_name> [--path /where/to/create] [--force]
```

- `--path` — directory to create the project in (default: current directory)
- `--force` — write into an existing non-empty folder

Without installing, you can still run it directly from this folder:

```bash
python create_fastapi_project.py payment_service --path ~/Documents/Projects
```

## What it creates

```
<project_name>/
├── app/
│   ├── main.py               # FastAPI app with lifespan, CORS, exception handlers
│   ├── exception_handler.py
│   ├── api/
│   │   ├── health.py         # /api/v1/health endpoint
│   │   └── v1/routes/router.py
│   ├── core/cors.py
│   ├── db/session.py         # async SQLAlchemy session setup
│   ├── models/base.py
│   ├── schemas/
│   ├── services/
│   ├── repository/
│   ├── enums/
│   └── utils/
├── configs/settings.py       # pydantic-settings, reads .env
├── requirements.txt          # empty, ready to fill
├── .env                      # pre-filled template (port, DB settings)
├── .gitignore
└── README.md
```

Every package folder gets an `__init__.py`. The generated project runs out of the box:

```bash
cd <project_name>
python -m venv venv && source venv/bin/activate
pip install fastapi 'uvicorn[standard]' pydantic-settings
uvicorn app.main:app --reload
```

Note: `app/db/session.py` builds its engine from the DB settings in `.env` — import it only once you've configured a database (also `pip install sqlalchemy asyncpg`).
