# OpsRelay

**IT Operations & Shift Handover Workspace**

A local-first portfolio application for tracking operational incidents, coordinating next actions and preparing structured shift handovers. Built with Python, FastAPI, SQLite and a responsive vanilla JavaScript interface.

## Features

- Severity-prioritized incident queue with search and status filters
- Active, critical, monitoring and resolved counters
- Incident ownership, lifecycle status and next action tracking
- Timestamped incident notes and persistent SQLite storage
- Markdown handover export for unresolved incidents, including the latest three notes per incident
- Synthetic demo incidents on first launch
- Docker Compose and Windows/Linux GitHub Actions tests

## Architecture

```mermaid
flowchart LR
    A[Browser dashboard] --> B[FastAPI REST API]
    B --> C[(SQLite)]
    B --> D[Markdown handover export]
```

## Quick start — Windows

Install Python 3.10+ and extract the project. Double-click `Start-OpsRelay.cmd`, or open the folder in VS Code and run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. The API documentation is at <http://127.0.0.1:8000/docs>. Stop with Ctrl+C.

## Docker

```bash
docker compose up --build
```

Open the same localhost URL. The named volume preserves data across restarts. On first launch the app seeds synthetic demo incidents; set `OPSRELAY_DEMO=0` before first initialization for an empty database. A database already initialized is not reseeded. Use `OPSRELAY_DB` to specify another SQLite file. Do not delete the database unless you intend to lose its contents.

## Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Scope and limitations

This is a local, single-workspace demonstration, not a production ITSM platform. It has no authentication, role-based access, encryption at rest, audit log of field changes, concurrency conflict detection, or integration with external ticketing systems. Keep it bound to localhost. Do not enter real customer, employer or confidential incident data. For production use, add authentication, authorization, privacy controls, backups and change auditing. The sample incidents are fictional.

## Roadmap

- Authentication and shift/team access controls
- Full incident audit history and SLA policies
- Configurable shift templates and reporting
- Optional integrations with monitoring and ticketing platforms

## License

MIT
