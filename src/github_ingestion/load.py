import os

import pandas as pd
import psycopg
from dotenv import load_dotenv
from psycopg import sql
from psycopg.types.json import Jsonb

# Load environment variables from .env
load_dotenv()

def get_connection():
    """Create and return a PostgreSQL database connection."""
    
    connection = psycopg.connect(
        host=os.getenv("POSTGRES_HOST"),
        port=os.getenv("POSTGRES_PORT"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD")
    )

    return connection


def create_pipeline_run():
    """Create a new pipeline run record and return its run ID."""
    with get_connection() as connection, connection.cursor() as cursor:
        cursor.execute("""
                INSERT INTO pipeline_runs
                DEFAULT VALUES
                RETURNING run_id;
            """)
        result = cursor.fetchone()
        if result is None:
            raise RuntimeError("Failed to create pipeline run")
        
        run_id = result[0]
    return run_id


def update_pipeline_run(
    run_id,
    status,
    fetched_count,
    validated_count,
    loaded_count,
    quarantined_count,
    error_message=None
):
    """Update an existing pipeline run with its final execution details."""

    with get_connection() as connection, connection.cursor() as cursor:
        cursor.execute("""
            UPDATE pipeline_runs
            SET
                finished_at = NOW(),
                status = %s,
                fetched_count = %s,
                validated_count = %s,
                loaded_count = %s,
                quarantined_count = %s,
                error_message = %s
            WHERE run_id = %s;
        """, (
            status,
            fetched_count,
            validated_count,
            loaded_count,
            quarantined_count,
            error_message,
            run_id
        ))

        if cursor.rowcount == 0:
            raise ValueError(f"No pipeline run found with ID: {run_id}")

def load_github_repositories(repository_dataframe, validated_repositories):
    """
    Insert or update validated GitHub repositories in PostgreSQL.

    The original GitHub API response is stored in the raw_payload JSONB column.
    """

    columns = [
        "id", "node_id", "name", "full_name",
        "owner_login", "owner_id", "owner_node_id", "owner_type",
        "description", "private", "fork", "html_url", "homepage",
        "language", "visibility", "archived", "disabled",
        "created_at", "updated_at", "pushed_at",
        "stargazers_count", "watchers_count", "forks_count",
        "open_issues_count", "size", "default_branch", "topics",
        "license_key", "license_name", "license_spdx_id"
    ]

    # Compose identifiers and placeholders as a psycopg SQL query.
    insert_columns = sql.SQL(", ").join(
        sql.Identifier(column) for column in columns + ["raw_payload"]
    )
    placeholders = sql.SQL(", ").join(
        sql.Placeholder() for _ in range(len(columns) + 1)
    )

    # Update all repository fields except the primary key when a repository
    # with the same GitHub ID already exists.
    update_columns: list[sql.Composable] = [
        sql.SQL("{} = EXCLUDED.{}").format(
            sql.Identifier(column), sql.Identifier(column)
        )
        for column in columns
        if column != "id"
    ]

    update_columns.extend([
        sql.SQL("raw_payload = EXCLUDED.raw_payload"),
        sql.SQL("ingested_at = NOW()")
    ])

    update_statement = sql.SQL(", ").join(update_columns)

    # Insert new repositories or update existing repositories.
    insert_query = sql.SQL("""
        INSERT INTO github_repos ({})
        VALUES ({})
        ON CONFLICT ({}) DO UPDATE SET
        {};
    """).format(
        insert_columns,
        placeholders,
        sql.Identifier("id"),
        update_statement,
    )
    records_to_load = []

    if len(repository_dataframe) != len(validated_repositories):
        raise ValueError(
            "DataFrame rows and validated repositories do not match."
        )

    # Match each DataFrame row with its original raw GitHub record.
    for row, repository in zip(
        repository_dataframe[columns].itertuples(index=False, name=None),
        validated_repositories
    ):
        cleaned_row = []

        for value in row:
            # Convert missing Pandas values to Python None (SQL NULL).
            if not isinstance(value, (list, dict, tuple)) and pd.isna(value):
                value = None

            # Convert Pandas timestamps into standard Python datetimes.
            elif isinstance(value, pd.Timestamp):
                value = value.to_pydatetime()

            # Convert NumPy scalar values into native Python values.
            elif callable(item := getattr(value, "item", None)):
                value = item()

            cleaned_row.append(value)

        # Preserve the original nested GitHub response as JSONB.
        cleaned_row.append(Jsonb(repository["raw_payload"]))

        records_to_load.append(tuple(cleaned_row))

    # Insert or update all repository records in one database transaction.
    with get_connection() as connection, connection.cursor() as cursor:
        cursor.executemany(insert_query, records_to_load)

    return len(records_to_load)

def load_quarantined_repositories(invalid_repositories, organization, run_id):
    """Store invalid GitHub repository records for investigation."""

    if not invalid_repositories:
        return 0

    insert_query = """
        INSERT INTO github_repos_quarantine (
            github_repo_id,
            full_name,
            organization,
            raw_payload,
            validation_errors,
            pipeline_run_id
        )
        VALUES (%s, %s, %s, %s, %s, %s);
    """

    records_to_quarantine = []

    for repository in invalid_repositories:
        raw_payload = repository["raw_payload"]

        github_repo_id = raw_payload.get("id")
        full_name = raw_payload.get("full_name")

        validation_errors = repository["validation_errors"]

        records_to_quarantine.append((
            github_repo_id,
            full_name,
            organization,
            Jsonb(raw_payload),
            Jsonb(validation_errors),
            run_id
        ))

    with get_connection() as connection, connection.cursor() as cursor:
        cursor.executemany(insert_query, records_to_quarantine)

    return len(records_to_quarantine)