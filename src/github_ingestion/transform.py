import pandas as pd
from pydantic import ValidationError

from github_ingestion.models import Repository


def transform_repositories(repositories):
    """
    Validate raw GitHub repository records and transform valid records
    into a flattened DataFrame.

    Invalid records are preserved with their validation errors
    for eventual storage in the quarantine table.
    """

    validated_repositories = []
    invalid_repositories = []

    # Validate each raw repository against our Pydantic model.
    for raw_repository in repositories:
        try:
            validated_repository = Repository.model_validate(raw_repository)

            # Keep both the validated object and original API response.
            # The original response will later be stored in the raw_payload column.
            validated_repositories.append({
                "validated": validated_repository,
                "raw_payload": raw_repository
            })

        except ValidationError as error:
            # Preserve invalid records and their validation errors
            # so they can be investigated and stored in quarantine.
            invalid_repositories.append({
                "raw_payload": raw_repository,
                "validation_errors": error.errors()
            })

    # Convert validated Pydantic objects into ordinary Python dictionaries.
    repository_dictionaries = [
        repository["validated"].model_dump()
        for repository in validated_repositories
    ]

    # Flatten nested dictionaries, such as owner and license information,
    # into individual DataFrame columns.
    repository_dataframe = pd.json_normalize(repository_dictionaries)

    # Rename flattened columns to match the PostgreSQL table column names.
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

    # Remove the original nested license column because its
    # individual fields have already been flattened.
    repository_dataframe = repository_dataframe.drop(columns=["license"])

    return repository_dataframe, validated_repositories, invalid_repositories