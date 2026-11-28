from verify_raw_data import load_repositories

from github_ingestion.transform import transform_repositories

organizations = ["stripe", "shopify", "microsoft"]

total_valid = 0
total_invalid = 0
total_repositories = 0

for organization in organizations:
    # Load the original repository records from the JSON file.
    repositories = load_repositories(organization)

    # Validate the records and transform the valid ones.
    repository_dataframe, validated_repositories, invalid_repositories = (
        transform_repositories(repositories)
    )

    # Update the overall validation counts.
    total_repositories += len(repositories)
    total_valid += len(validated_repositories)
    total_invalid += len(invalid_repositories)

    print(f"\n{organization.upper()}")

    print(f"Valid repositories: {len(validated_repositories)}")
    print(f"Invalid repositories: {len(invalid_repositories)}")
    print(f"DataFrame shape: {repository_dataframe.shape}")


print("\nOVERALL TRANSFORMATION SUMMARY")

print(f"Total repositories: {total_repositories}")
print(f"Valid repositories: {total_valid}")
print(f"Invalid repositories: {total_invalid}")