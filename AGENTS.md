# Repository Guidelines

## Project Structure & Module Organization

This is a FastAPI blog CRUD API. The app entry point is `app/main.py`; the root `main.py` only re-exports `app` for compatibility. Shared database setup lives in `app/db/session.py`. Blog post code is grouped by feature under `app/posts/`: `router.py` for HTTP endpoints, `service.py` for persistence logic, `models.py` for SQLAlchemy models, and `schemas.py` for Pydantic request/response models.

Tests live in `tests/`. The local `venv/`, SQLite `blog.db`, caches, and bytecode files are generated artifacts and should not be edited or committed.

## Build, Test, and Development Commands

- `source venv/bin/activate`: activates the existing local virtual environment.
- `python -m pip install -r requirements.txt`: installs FastAPI, Uvicorn, SQLAlchemy, Pytest, and HTTPX.
- `uvicorn app.main:app --reload`: runs the API locally with reload enabled.
- `python -m pytest`: runs the endpoint test suite.

The app has no build step. For local verification, start Uvicorn and visit `http://127.0.0.1:8000/posts`; an empty database returns `[]`.

## Coding Style & Naming Conventions

Use standard Python style: 4-space indentation, clear snake_case function names, and short route handler names that describe endpoint behavior. Keep the FastAPI application object named `app` so commands like `uvicorn app.main:app --reload` keep working.

Group imports in the usual order: standard library, third-party packages, then local modules. Prefer type hints for new request/response helpers and Pydantic models as the project expands.

## Testing Guidelines

Add tests under `tests/` using file names like `test_main.py` or `test_<feature>.py`. Use FastAPI's `TestClient` for endpoint tests and keep each test focused on one behavior, such as status code, response body, or validation error. Current post tests use an in-memory SQLite database override.

Before opening a pull request, run `python -m pytest`. Add or update tests for every API behavior change.

## Commit & Pull Request Guidelines

This directory has no Git history available, so there is no existing commit convention to follow. Use concise imperative commit messages, for example `Add health check endpoint` or `Document local run commands`.

Pull requests should describe the change, list manual or automated verification steps, and call out any dependency or configuration changes. Include example requests/responses for API changes when helpful.

## Security & Configuration Tips

Do not store secrets in source files. Use environment variables for future configuration, and document required variables in a committed example file such as `.env.example`. Keep `venv/`, `__pycache__/`, and other generated files out of version control.
