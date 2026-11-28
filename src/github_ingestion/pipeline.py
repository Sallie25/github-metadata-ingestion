from github_ingestion.extract import get_repositories
from github_ingestion.load import (
    create_pipeline_run,
    load_github_repositories,
    load_quarantined_repositories,
    update_pipeline_run,
)
from github_ingestion.transform import transform_repositories


def run_pipeline():
    """Run the complete GitHub repository metadata ingestion pipeline."""

    organizations = ["stripe", "shopify", "microsoft"]

    # Track the total number of records processed across all organizations.
    fetched_count = 0
    validated_count = 0
    loaded_count = 0
    quarantined_count = 0

    # Create a database record to track this pipeline execution.
    run_id = create_pipeline_run()

    try:
        for organization in organizations:
            print(f"\nProcessing {organization.upper()}...")

            # Extract repository records from GitHub.
            repositories = get_repositories(organization)
            fetched_count += len(repositories)

            # Validate the records and flatten the valid ones.
            repository_dataframe, validated_repositories, invalid_repositories = (
                transform_repositories(repositories)
            )

            validated_count += len(validated_repositories)

            # Load valid repositories into the main table.
            organization_loaded = load_github_repositories(
                repository_dataframe,
                validated_repositories
            )
            loaded_count += organization_loaded

            # Store invalid repositories in the quarantine table.
            organization_quarantined = load_quarantined_repositories(
                invalid_repositories,
                organization,
                run_id
            )
            quarantined_count += organization_quarantined

            print(f"Fetched: {len(repositories)}")
            print(f"Validated: {len(validated_repositories)}")
            print(f"Loaded: {organization_loaded}")
            print(f"Quarantined: {organization_quarantined}")

        # Mark the run as successful or partial, depending on validation results.
        status = "partial" if quarantined_count > 0 else "success"

        update_pipeline_run(
            run_id,
            status,
            fetched_count,
            validated_count,
            loaded_count,
            quarantined_count
        )

        print("\nPIPELINE COMPLETED")
        print(f"Run ID: {run_id}")
        print(f"Status: {status}")
        print(f"Total fetched: {fetched_count}")
        print(f"Total validated: {validated_count}")
        print(f"Total loaded: {loaded_count}")
        print(f"Total quarantined: {quarantined_count}")

    except Exception as error:
        # Attempt to record the pipeline failure.
        try:
            update_pipeline_run(
                run_id,
                "failed",
                fetched_count,
                validated_count,
                loaded_count,
                quarantined_count,
                error_message=str(error)
            )

        except Exception as tracking_error:
            # Report if we could not record the failure in PostgreSQL.
            print(f"Could not update pipeline run: {tracking_error}")

        # Re-raise the original error so Airflow detects the failure.
        raise