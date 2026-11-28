import pandas as pd
from pydantic import ValidationError
from verify_raw_data import load_repositories

from github_ingestion.models import Repository

organizations = ["stripe", "shopify", "microsoft"]

total_valid = 0
total_invalid = 0

validated_repositories = []

for organization in organizations:
    repositories = load_repositories(organization)

    organization_valid = 0
    organization_invalid = 0

    for repository in repositories:
        try:
            validated_repository = Repository.model_validate(repository)
            validated_repositories.append(validated_repository)

            total_valid += 1
            organization_valid += 1

        except ValidationError:
            total_invalid += 1

            organization_invalid += 1

    print(
    f"{organization}: "
    f"{organization_valid} valid, "
    f"{organization_invalid} invalid"
    )

    

print("\nValidation Summary")
print(f"Valid repositories: {total_valid}")
print(f"Invalid repositories: {total_invalid}")
print(f"Total repositories: {total_valid + total_invalid}")
print(f"Stored validated objects: {len(validated_repositories)}")


# Serialization and model_dump

repository_dictionaries = [
    repository.model_dump()
    for repository in validated_repositories
]

repository_dataframe = pd.json_normalize(repository_dictionaries)

repository_dataframe = repository_dataframe.drop(columns=["license"])

repository_dataframe = repository_dataframe.rename(
    columns={
        "owner.login": "owner_login",
        "owner.id": "owner_id",
        "owner.node_id": "owner_node_id",
        "owner.type": "owner_type",
        "license.key": "license_key",
        "license.name": "license_name",
        "license.spdx_id": "license_spdx_id"
    }
)
print("\nTopics column investigation:")
print(repository_dataframe["topics"].map(type).value_counts())

print("\nFirst 10 topic values:")
print(repository_dataframe["topics"].head(10).to_list())

print("\nNormalized DataFrame:")
print(repository_dataframe.shape)

print("\nNormalized column names:")
print(repository_dataframe.columns.tolist())

print("\nNormalized repository table:")
print(repository_dataframe.head())

print("\nDataFrame data types:")
print(repository_dataframe.dtypes)

print("\nMissing values per column:")
print(repository_dataframe.isna().sum()) 

print("\nNumeric column summary:")
print(repository_dataframe.describe())

print("\nBoolean column summary:")

boolean_columns = [
    "private",
    "fork",
    "archived",
    "disabled"
]

for column in boolean_columns:
    print(f"\n{column}:")
    print(repository_dataframe[column].value_counts())