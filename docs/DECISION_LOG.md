# AEGIS Football Intelligence

## Architecture Decision Log

This document records important project decisions.

## ADR-001: Independent Project

Date: 2026-12-08

Status: Accepted

AFI is developed as a new independent project without
reusing legacy DFIP or Football Manager implementations.

## ADR-002: Python 3.12

Date: 2026-12-08

Status: Accepted

Python 3.12 is the standard development version.

Each development computer uses its own virtual
environment.

## ADR-003: Private GitHub Repository

Date: 2026-12-08

Status: Accepted

GitHub is the central source code repository.

Credentials, private data, databases and large artifacts
are excluded from version control.

## ADR-004: Desktop and Tablet Support

Date: 2026-12-08

Status: Accepted

Desktop and tablet support are fundamental product
requirements.

The platform provides desktop analysis, pitchside,
training ground and presentation workspaces.

## ADR-005: Human-in-the-Lead

Date: 2026-12-08

Status: Accepted

AI supports professional football decisions.

Coaches, analysts, scouts and management retain final
decision-making authority.

## ADR-006: Client-Server Architecture

Date: 2026-12-08

Status: Proposed

FastAPI and React are proposed for the backend and
frontend architecture.

The final implementation is subject to technical
validation.

## ADR-007: Progressive Dependency Adoption

Date: 2026-12-08

Status: Accepted

Dependencies are introduced when required by the
current implementation.

Node.js, PostgreSQL and Docker are deferred until
their respective implementation stages.

## ADR-008: Professional Engineering Standards

Date: 2026-12-08

Status: Accepted

The project follows PEP 8, automated testing, static
analysis, version control and documented decisions.

## ADR-009: Data Governance

Date: 2026-12-08

Status: Accepted

Data quality, provenance, privacy and usage rights
must be evaluated before integration.

Synthetic data must always be clearly identified.

## ADR-010: Development Hardware

Date: 2026-12-08

Status: Accepted

The core application must operate without a dedicated
GPU.

GPU acceleration is optional and used for suitable
machine learning, deep learning and computer vision
workloads.

## ADR-011: Documentation Language

Date: 2026-12-08

Status: Proposed

Source code, project documentation and Git commits
use English to support an international portfolio.

---

## ADR-012 — Local Development Port

**Date:** 2026-12-08

**Status:** Accepted

### Context

TCP port 8000 is occupied by a Windows system process
and is included in the Windows TCP port exclusion list
on the development laptop.

### Decision

Use TCP port 8080 for local AFI development.

Bind the development server to 127.0.0.1 by default.

### Consequences

- No operating system configuration changes are required.
- The application remains accessible locally.
- External device access requires separate validation.
- Corporate security policies must be respected.

---

## ADR-013 — Dependency Version Locking

**Date:** 2026-12-08

**Status:** Accepted

### Decision

Maintain separate runtime and development requirements.

Record the tested Python environment in
requirements-lock.txt.

### Known Technical Debt

Starlette currently reports a deprecation warning
for HTTPX integration with TestClient.

All automated tests pass with the current dependency
versions. Migration to HTTPX2 requires separate
compatibility validation.

---

## ADR-014 — Git Line Ending Normalization

**Date:** 2026-12-08

**Status:** Accepted

### Decision

Use LF line endings for source code and text files.

Maintain repository-specific normalization rules
in .gitattributes.

Windows batch and command scripts may use CRLF.

### Rationale

Ensure consistent source formatting across
development environments and minimize unnecessary
Git differences.

---

## ADR-015 - API Endpoint Security

Date: 2026-12-16

Status: Accepted

### Decision

Restrict API provider requests to validated relative
endpoint paths.

### Rationale

Reduce the risk of sending API credentials to
unauthorized external hosts.

### Consequences

- Absolute URLs are rejected.
- Protocol-relative URLs are rejected.
- Path traversal patterns are rejected.
- Double slashes are rejected.
- Query parameters must use the params argument.

---

## ADR-016 - API Usage Monitoring

Date: 2026-12-16

Status: Accepted

### Decision

Implement API usage monitoring as a separate
application service.

Use an immutable API usage snapshot and a
configurable in-memory cache.

The default cache duration is 300 seconds.

### Rationale

- Reduce unnecessary provider requests.
- Monitor available API capacity.
- Separate monitoring from data retrieval.
- Enable future dashboard integration.
- Support deterministic automated testing.

### Consequences

- Cached status may be up to 300 seconds old.
- Forced refresh is supported.
- Cache state is local to the service instance.
- Cache state is not persistent.
- Concurrent access requires future consideration.
- Monitoring does not enforce API request limits.

---

## ADR-017 - Football Data Engine Validation

Date: 2026-12-16

Status: Accepted

### Decision

Accept Build 0.1.1 as the technical foundation
for Competition Intelligence.

### Validation

- 42 automated tests passed.
- Backend coverage reached 100 percent.
- All measured branches were covered.
- Ruff and Mypy validation passed.
- Live Eredivisie data retrieval succeeded.
- All 18 standings entries were retrieved.
- Live API usage monitoring succeeded.

### Consequences

Competition Intelligence development may proceed.

Data licensing and production readiness require
separate validation.


---

## ADR-018 - Validated Competition Data Models

Date: 2026-12-16

Status: Accepted

### Decision

Use Pydantic models for structured competition
information, standings entries and competition snapshots.

Separate provider responses from application-level
football data models.

Declare Pydantic as an explicit runtime dependency.

### Rationale

- Improve data consistency.
- Validate incoming provider data.
- Establish reusable football data structures.
- Support static analysis and automated testing.
- Prepare future analytics and machine learning modules.

### Consequences

Provider-specific response structures are translated
into application-level models.

Additional domain validation will be introduced
as football intelligence capabilities expand.

---

## ADR-019 - Competition Dashboard Caching

Date: 2026-12-16

Status: Accepted

### Decision

Implement a dedicated CompetitionDashboardService.

Combine competition data and API usage information
into an immutable dashboard snapshot.

Use a default cache duration of 300 seconds.

Protect dashboard cache access with a process-local lock.

Support explicit forced refresh requests.

### Rationale

- Reduce unnecessary API requests.
- Improve dashboard responsiveness.
- Maintain consistent dashboard snapshots.
- Support concurrent requests within one process.
- Separate data retrieval from presentation.

### Consequences

- Cached dashboard data may be up to 300 seconds old.
- Cache state is local to the application process.
- Cache state is not persistent.
- Forced refresh bypasses the dashboard cache.
- Automatic API quota enforcement remains deferred.

---

## ADR-020 - Graceful Provider Degradation

Date: 2026-12-16

Status: Accepted

### Decision

Keep competition data available when API usage
monitoring temporarily fails.

Return a controlled HTTP 503 response when essential
competition data cannot be retrieved.

Do not expose internal provider errors or credentials
through the user interface.

Close provider connections after retrieval.

### Rationale

Supporting service failures must not unnecessarily
disable essential football intelligence functionality.

---

## ADR-021 - Progressive Frontend Implementation

Date: 2026-12-16

Status: Accepted

### Decision

Continue the initial football intelligence modules
using FastAPI, Jinja2, HTML and CSS.

Defer React adoption until its additional complexity
provides demonstrable product value.

### Rationale

- Deliver working functionality rapidly.
- Reduce unnecessary infrastructure dependencies.
- Maintain desktop and tablet compatibility.
- Prioritize demonstrable football intelligence.
- Support progressive frontend development.

### Consequences

React remains a proposed future frontend option.

The existing client-server architecture is retained.

---

## ADR-022 - AEGIS Branding and External Logos

Date: 2026-12-16

Status: Accepted

### Decision

Integrate the approved AEGIS corporate branding
into the application header and browser favicon.

Prepare competition and club logo rendering using
provider-supplied image URLs.

Keep external football logo rendering disabled
until applicable usage rights have been verified.

### Consequences

- AEGIS branding is available throughout the application.
- External football logos are optional.
- API access does not establish logo redistribution rights.
- Public deployment requires separate rights validation.

---

## ADR-023 - Central Application Version

Date: 2026-12-16

Status: Accepted

### Decision

Maintain the application name and version in:

backend/core/version.py

Use the central version configuration across the
FastAPI application, health endpoint and templates.

### Rationale

Prevent inconsistent release identifiers between
application components.

---

## ADR-024 - Competition Intelligence Validation

Date: 2026-12-16

Status: Accepted

### Decision

Accept Build 0.1.2 as the technical foundation
for Fixture Intelligence.

### Validation

- 67 automated tests passed.
- Backend coverage reached 98 percent.
- Competition dashboard coverage reached 100 percent.
- Competition route coverage reached 100 percent.
- Ruff linting and formatting passed.
- Mypy strict validation passed.
- Dependency validation passed.
- Live competition data retrieval succeeded.
- Live API usage monitoring succeeded.
- Desktop browser rendering succeeded.
- Tablet browser emulation succeeded.

### Consequences

Fixture Intelligence development may proceed.

Remaining visual enhancements and non-blocking
technical debt are documented and deferred.

Production readiness, external data rights and
physical tablet operation require separate validation.
