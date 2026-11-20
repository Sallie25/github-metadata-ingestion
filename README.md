
# GitHub Repository Metadata Ingestion Pipeline

## Project Overview

A production-style data engineering pipeline that extracts
GitHub repository metadata from multiple organizations,
validates records, and loads them into PostgreSQL.

## Technology Stack

- Python
- Apache Airflow
- PostgreSQL
- Docker Compose
- GitHub REST API
- Pydantic v2
- uv
- Pytest

## Target Organizations

- Stripe
- Shopify
- Microsoft

## Project Status

Phase 0: Repository and environment setup.

## Architecture

GitHub REST API → Apache Airflow → Raw JSON Storage
→ Pydantic Validation → PostgreSQL
→ Data Quality Reporting

## Security

Secrets and environment-specific configuration are
stored in a local .env file and excluded from Git.
