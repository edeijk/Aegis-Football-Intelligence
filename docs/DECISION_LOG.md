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
