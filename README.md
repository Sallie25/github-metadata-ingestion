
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

The core ingestion pipeline is implemented and successfully orchestrated with Apache Airflow.

Current capabilities:
- Extracts repository metadata from Stripe, Shopify, and Microsoft.
- Validates API responses using Pydantic.
- Transforms and loads repository records into PostgreSQL.
- Tracks pipeline execution statistics and run status.
- Supports record quarantine and database upserts.
- Runs automatically on a daily schedule through Apache Airflow.

## Architecture

The diagram below illustrates the end-to-end architecture of the
GitHub Repository Metadata Ingestion Pipeline.

![GitHub Repository Metadata Ingestion Pipeline Architecture](mermaid_diagram.png)

## How It Works

1. **Extraction:** Fetches repository metadata from the GitHub REST API for the selected organizations.
2. **Validation:** Uses Pydantic models to validate the structure and types of incoming repository data.
3. **Transformation:** Prepares validated records for database loading.
4. **Loading:** Loads repository metadata into PostgreSQL using upsert operations to handle existing records.
5. **Pipeline Tracking:** Records execution status, processing counts, and quarantined records in PostgreSQL.
6. **Orchestration:** Apache Airflow schedules and monitors the pipeline's daily execution.

## Database Schema

The pipeline uses PostgreSQL to store repository metadata,
track pipeline executions, and isolate records that fail
validation.

The database consists of three main tables:

- `github_repos`: Stores validated GitHub repository metadata.
- `pipeline_runs`: Tracks individual pipeline executions and processing statistics.
- `github_repos_quarantine`: Stores records that fail validation or processing.


## Authentication and Rate Limits

The pipeline uses GitHub token authentication to access the GitHub REST API.

Authentication helps increase the API rate limit compared
to unauthenticated requests.

The GitHub token is stored securely as an environment
variable and is not committed to version control.

During initial extraction testing, unauthenticated requests
reached GitHub's API rate limit when fetching Microsoft's
repositories. Using token authentication resolved this issue.

## Running the Pipeline

The pipeline is orchestrated using Apache Airflow and runs
automatically every day at 00:00 UTC.

It can also be triggered manually from the Airflow web interface.

The ingestion process connects to PostgreSQL using
environment-based configuration.

Ensure the required environment variables, GitHub token,
PostgreSQL database, and Airflow services are configured
before execution.

## Security

Secrets and environment-specific configuration are
stored in a local .env file and excluded from Git.
