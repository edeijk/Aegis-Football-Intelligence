# AEGIS Football Intelligence

## Technical Architecture

Version: 0.1

Status: Proposed

## Architecture Principles

AFI uses a modular client-server architecture.

The user interface is separated from business logic,
data processing and artificial intelligence.

Heavy computational workloads are executed independently
from desktop and tablet user interfaces.

## Proposed Technology Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Backend | FastAPI |
| Frontend | React |
| Frontend language | TypeScript |
| Styling | Tailwind CSS |
| Tablet delivery | Progressive Web App |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Data processing | Pandas, NumPy |
| Visualization | Plotly, mplsoccer |
| Machine learning | Scikit-learn, XGBoost |
| Deep learning | PyTorch |
| Computer vision | YOLO, OpenCV |
| Backend testing | Pytest |
| Frontend testing | Playwright |
| Code quality | Ruff, Mypy |
| Version control | Git, GitHub |
| Deployment | Docker |

## Development Environments

### Work Laptop

Subject to employer authorization:

- Core application development.
- Backend and frontend development.
- Data analytics.
- CPU-based testing.
- Documentation.

### Private Workstation

- Full application development.
- NVIDIA RTX 5070 Ti GPU acceleration.
- Machine learning experiments.
- Deep learning model training.
- Computer vision and video processing.

### Tablet

- Pitchside workspace.
- Training ground workspace.
- Selected analytical results.
- Touch-friendly interaction.

## Repository Strategy

A single private GitHub repository contains application
source code, tests, configuration templates and
documentation.

Local environments, credentials, private datasets,
databases and large model artifacts are excluded.

## Data Sources

Candidate data sources:

- API-Football PRO.
- StatsBomb Open Data.
- Metrica Sports sample data.
- SkillCorner Open Data.
- Authorized club data.
- Authorized video and tracking data.
- Synthetic demonstration datasets.

Coverage and usage rights must be verified before
integration and professional deployment.

## Implementation Strategy

Dependencies are introduced only when required.

The initial implementation focuses on a working backend
and a responsive professional user interface.

GPU-dependent functionality remains optional.

Architecture decisions are recorded in DECISION_LOG.md.
