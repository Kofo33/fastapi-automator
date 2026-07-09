#!/usr/bin/env python3
"""
FastAPI Project Automator
=========================
Scaffolds a new FastAPI project with the standard folder layout
(modeled on the Redtech Monitoring System structure).

Usage:
    python create_fastapi_project.py <project_name> [--path /where/to/create] [--force]

Example:
    python create_fastapi_project.py payment_service --path ~/Documents/Projects
"""

import argparse
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# File templates
# ---------------------------------------------------------------------------

MAIN_PY = '''import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.api.v1.routes.router import api_router
from app.core.cors import configure_cors
from app.exception_handler import http_exception_handler, global_exception_handler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("{project_name}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up...")
    yield
    logger.info("Shutting down...")


# Initializing FastAPI
app = FastAPI(title="{project_title}", lifespan=lifespan)
configure_cors(app)
app.include_router(api_router)

# Register exception handlers
app.add_exception_handler(HTTPException, http_exception_handler)  # type: ignore[arg-type]
app.add_exception_handler(Exception, global_exception_handler)
'''

ROUTER_PY = '''from fastapi import APIRouter

from app.api.health import health_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(router=health_router, tags=["System Endpoints"])
'''

HEALTH_PY = '''from fastapi import APIRouter

health_router = APIRouter()


@health_router.get("/health")
async def health_check():
    return {"status": "ok"}
'''

CORS_PY = '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from configs.settings import settings


def configure_cors(app: FastAPI):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
'''

EXCEPTION_HANDLER_PY = '''import logging

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "message": exc.detail},
    )


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"success": False, "message": "Internal server error"},
    )
'''

SETTINGS_PY = '''from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # CORS
    allowed_origins: List[str] = ["*"]

    app_name: str = "{project_title}"
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=False, alias="DEBUG")

    # App Port
    app_port: int = Field(default=8000, alias="APP_PORT")

    # DB Settings (fill in .env when you add a database)
    db_name: str = Field(default="", alias="DB_NAME")
    db_user: str = Field(default="", alias="DB_USER")
    db_password: str = Field(default="", alias="DB_PASSWORD")
    db_host: str = Field(default="", alias="DB_HOST")
    db_port: str = Field(default="5432", alias="DB_PORT")

    @property
    def db_url(self) -> str:
        return (
            f"postgresql+asyncpg://{{self.db_user}}:{{self.db_password}}"
            f"@{{self.db_host}}:{{self.db_port}}/{{self.db_name}}"
        )


settings = Settings()
'''

SESSION_PY = '''from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from configs.settings import settings

DATABASE_URL = settings.db_url

engine = create_async_engine(
    DATABASE_URL,
    echo=settings.debug,
    future=True,
    pool_pre_ping=True,
    pool_recycle=1800,
    pool_size=5,
    max_overflow=10,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    autoflush=False,
    class_=AsyncSession,
)


# For routes
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


# For background tasks or manual operations
@asynccontextmanager
async def get_session_context():
    async with AsyncSessionLocal() as session:
        yield session
'''

MODELS_BASE_PY = '''from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
'''

ENV_TEMPLATE = '''ENVIRONMENT=development
DEBUG=True
APP_PORT=8000

# DB Settings
DB_NAME=
DB_USER=
DB_PASSWORD=
DB_HOST=
DB_PORT=5432
'''

GITIGNORE = '''__pycache__/
*.py[cod]
.env
.venv/
venv/
.idea/
.vscode/
.DS_Store
*.egg-info/
.pytest_cache/
'''

README_TEMPLATE = '''# {project_title}

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

Docs: http://localhost:8000/docs
Health check: http://localhost:8000/api/v1/health
'''

# ---------------------------------------------------------------------------
# Project structure definition
# ---------------------------------------------------------------------------

# Folders that only need an __init__.py
PACKAGE_DIRS = [
    "app",
    "app/api",
    "app/api/v1",
    "app/api/v1/routes",
    "app/core",
    "app/db",
    "app/models",
    "app/schemas",
    "app/services",
    "app/repository",
    "app/enums",
    "app/utils",
    "configs",
]


def build_files(project_name: str) -> dict:
    """Map of relative path -> file content for the new project."""
    project_title = project_name.replace("_", " ").replace("-", " ").title()
    fmt = {"project_name": project_name, "project_title": project_title}

    return {
        "app/main.py": MAIN_PY.format(**fmt),
        "app/exception_handler.py": EXCEPTION_HANDLER_PY,
        "app/api/health.py": HEALTH_PY,
        "app/api/v1/routes/router.py": ROUTER_PY,
        "app/core/cors.py": CORS_PY,
        "app/db/session.py": SESSION_PY,
        "app/models/base.py": MODELS_BASE_PY,
        "configs/settings.py": SETTINGS_PY.format(**fmt),
        "requirements.txt": "",
        ".env": ENV_TEMPLATE,
        ".gitignore": GITIGNORE,
        "README.md": README_TEMPLATE.format(**fmt),
    }


def create_project(name: str, base_path: Path, force: bool = False) -> Path:
    root = base_path / name

    if root.exists() and any(root.iterdir()) and not force:
        sys.exit(f"Error: '{root}' already exists and is not empty. Use --force to write anyway.")

    # Create package folders with __init__.py
    for rel_dir in PACKAGE_DIRS:
        pkg = root / rel_dir
        pkg.mkdir(parents=True, exist_ok=True)
        (pkg / "__init__.py").touch()

    # Write template files
    for rel_path, content in build_files(name).items():
        target = root / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    return root


def main():
    parser = argparse.ArgumentParser(description="Scaffold a new FastAPI project.")
    parser.add_argument("name", help="Project name (used as the folder name, e.g. payment_service)")
    parser.add_argument(
        "--path",
        default=".",
        help="Directory to create the project in (default: current directory)",
    )
    parser.add_argument("--force", action="store_true", help="Write into an existing non-empty folder")
    args = parser.parse_args()

    base_path = Path(args.path).expanduser().resolve()
    if not base_path.exists():
        sys.exit(f"Error: base path '{base_path}' does not exist.")

    root = create_project(args.name, base_path, force=args.force)

    print(f"Created FastAPI project at: {root}\n")
    for path in sorted(root.rglob("*")):
        if "__pycache__" in path.parts:
            continue
        print(f"  {path.relative_to(root)}")
    print("\nNext steps:")
    print(f"  cd '{root}'")
    print("  python -m venv venv && source venv/bin/activate")
    print("  pip install fastapi 'uvicorn[standard]' pydantic-settings")
    print("  uvicorn app.main:app --reload")


if __name__ == "__main__":
    main()
