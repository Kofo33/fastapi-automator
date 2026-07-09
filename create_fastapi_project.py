#!/usr/bin/env python3
"""Thin wrapper so the automator can still be run directly:
    python create_fastapi_project.py <project_name> [--path DIR] [--force]

The real implementation lives in fastapi_automator/cli.py; prefer the
installed `create-fastapi-project` command (see README).
"""

from fastapi_automator.cli import main

if __name__ == "__main__":
    main()
