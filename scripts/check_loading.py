from verify_raw_data import load_repositories

from github_ingestion.load import load_github_repositories
from github_ingestion.transform import transform_repositories

organizations = ["stripe", "shopify", "microsoft"]

total_loaded = 0

for organization in organizations:
    print(f"\nLoading {organization.upper()} repositories...")

    # Read the original GitHub API records.
    repositories = load_repositories(organization)

    # Validate the records and flatten the valid ones.
    repository_dataframe, validated_repositories, invalid_repositories = (
        transform_repositories(repositories)
    )

    # Load the valid repositories into PostgreSQL.
    loaded_count = load_github_repositories(
        repository_dataframe,
        validated_repositories
    )

    total_loaded += loaded_count

    print(f"Repositories loaded: {loaded_count}")
    print(f"Repositories quarantined: {len(invalid_repositories)}")

print("\nLOADING SUMMARY")
print(f"Total repositories loaded: {total_loaded}")