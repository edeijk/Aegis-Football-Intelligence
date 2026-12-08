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