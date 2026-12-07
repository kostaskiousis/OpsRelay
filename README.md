
<div align="center">

# OpsRelay

### IT Operations & Shift Handover Workspace

**Track incidents. Coordinate operations. Simplify shift handovers.**

[![Release](https://img.shields.io/badge/Release-v1.0.0-2563EB?style=for-the-badge)](https://github.com/kostaskiousis/OpsRelay/releases)
[![CI](https://github.com/kostaskiousis/OpsRelay/actions/workflows/ci.yml/badge.svg)](https://github.com/kostaskiousis/OpsRelay/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge)](LICENSE)

<img src="https://skillicons.dev/icons?i=python,fastapi,sqlite,js,html,css,docker,githubactions&theme=dark" alt="Technology stack" />

</div>

---

## Overview

OpsRelay is a lightweight, local-first IT Operations workspace designed around the daily workflows of Network Operations Centers (NOC), infrastructure teams and system administrators.

It centralizes incident tracking, operational notes, ownership, follow-up actions and shift handover reporting into a single responsive dashboard.

## Key Features

| Feature | Description |
| :--- | :--- |
| Incident Management | Create and track operational incidents |
| Severity Management | Critical, High, Medium and Low priorities |
| Operations Dashboard | Active, critical, monitoring and resolved counters |
| Incident Ownership | Assign responsibility and define next actions |
| Incident Notes | Maintain timestamped operational updates |
| Search & Filtering | Quickly locate relevant incidents |
| Shift Handover | Export unresolved incidents as Markdown reports |
| Persistent Storage | Local SQLite database |
| REST API | FastAPI with interactive Swagger documentation |
| Responsive UI | Modern dark operations dashboard |
| Containerization | Docker Compose support |
| Continuous Integration | Automated Windows and Linux test workflows |

---

## Architecture

```mermaid
flowchart LR
    A[Operations Dashboard] --> B[FastAPI REST API]
    B --> C[(SQLite Database)]
    B --> D[Incident Management]
    B --> E[Shift Handover Export]
    D --> C
    E --> F[Markdown Report]
```

## Technology Stack

| Layer | Technology |
| :--- | :--- |
| Backend | Python, FastAPI |
| Frontend | HTML5, CSS3, JavaScript |
| Database | SQLite |
| API Documentation | Swagger / OpenAPI |
| Containerization | Docker, Docker Compose |
| Testing | Pytest |
| CI | GitHub Actions |
| Version Control | Git & GitHub |

---

## Getting Started

### Prerequisites

- Python 3.10+
- Git
- Docker (optional)

### Clone Repository

```bash
git clone https://github.com/kostaskiousis/OpsRelay.git
cd OpsRelay
```

### Windows Quick Start

Run:

```powershell
.\Start-OpsRelay.cmd
```

### Manual Installation

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

| Service | Address |
| :--- | :--- |
| Dashboard | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

### Docker Deployment

```bash
docker compose up --build
```

The application is available at:

http://127.0.0.1:8000

---

## Project Structure

```text
OpsRelay/
├── .github/
│   └── workflows/
│       └── ci.yml
├── app/
│   └── main.py
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── tests/
│   └── test_app.py
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── requirements-dev.txt
├── Start-OpsRelay.cmd
├── LICENSE
└── README.md
```

## Automated Testing

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

GitHub Actions is configured to run tests on Windows and Linux.

## Use Cases

- Network Operations Centers
- IT Infrastructure Operations
- System Administration
- Incident Coordination
- Technical Support Teams
- Shift Handover Management
- Operational Reporting

---

## Data & Configuration

OpsRelay includes fictional demonstration incidents on first launch.

Set `OPSRELAY_DEMO=0` before the first database initialization to start with an empty workspace.

Use `OPSRELAY_DB` to configure an alternative SQLite database file.

Docker uses persistent storage to preserve records across container restarts.

## Security & Limitations

OpsRelay is a portfolio demonstration designed for local use.

The current version does not include authentication, role-based access control, encryption at rest, full audit history or external ticketing integrations.

Keep the application bound to localhost and use fictional or sanitized data. Additional security controls are required before production deployment.

---

## Development Roadmap

### v1.0.0 — Initial Release

- [x] Incident Management
- [x] Operations Dashboard
- [x] SQLite Persistence
- [x] Shift Handover Export
- [x] REST API
- [x] Docker Support
- [x] CI Configuration

### Future Development

- [ ] User Authentication
- [ ] Role-Based Access Control
- [ ] SLA Management
- [ ] Incident Audit History
- [ ] Team Management
- [ ] Monitoring Integrations
- [ ] Email Notifications
- [ ] Advanced Reporting
- [ ] Configurable Shift Templates

---

## Author

<div align="center">

### Konstantinos Kiousis

System Administration · Infrastructure Engineering · IT Automation

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Konstantinos_Kiousis-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/konstantinos-kiousis-0019bb218/)

[![GitHub](https://img.shields.io/badge/GitHub-kostaskiousis-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/kostaskiousis)

</div>

## License

Distributed under the MIT License.

---

<div align="center">

**Reliable Operations. Structured Incidents. Seamless Handovers.**

OpsRelay — Built for IT Operations.

</div>
