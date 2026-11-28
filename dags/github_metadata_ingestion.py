from datetime import datetime

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import dag


@dag(
    dag_id="github_repository_metadata_ingestion",
    schedule="0 0 * * *",
    start_date=datetime(2026, 11, 28),
    catchup=False,
    tags=["github", "metadata", "postgres"],
)
def github_repository_metadata_ingestion():

    run_pipeline = BashOperator(
        task_id="run_github_ingestion",
        bash_command=(
            "/home/airflow/github-ingestion-venv/bin/python "
            "-c 'from github_ingestion.pipeline import run_pipeline; run_pipeline()'"
        ),
    )


github_repository_metadata_ingestion()