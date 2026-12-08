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
