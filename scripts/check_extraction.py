import json
from pathlib import Path
from pprint import pprint

from github_ingestion.extract import get_repositories

organizations = ["stripe", "shopify", "microsoft"]
# organizations = ["microsoft"]

raw_data_directory = Path("data/raw")

raw_data_directory.mkdir(parents=True, exist_ok=True)


for organization in organizations:
    repositories = get_repositories(organization)

    output_file = raw_data_directory / f"{organization}_repositories.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(repositories, file, indent=4, ensure_ascii=False)

    print(f"Raw data saved to: {output_file}")

    print(
        f"{organization}: "
        f"{len(repositories)} repositories retrieved"
    )


    if repositories:
        print("\nFormatted GitHub repository response:")

        pprint(repositories[0], indent=4, sort_dicts=False)

        print("\nFields returned by GitHub:")
        print(repositories[0].keys())
    
        print("\nFields inside the owner object:")
        print(repositories[0]["owner"].keys())
    
    
        fields_to_inspect = [
            "id",
            "node_id",
            "name",
            "full_name",
            "description",
            "language",
            "homepage",
            "visibility",
            "license",
            "topics",
            "default_branch",
        ]
    
        print("\nChecking fields for missing values:")
    
        for field in fields_to_inspect:
            missing_count = sum(
                1 for repository in repositories
                if repository.get(field) is None
            )
    
            print(f"{field}: {missing_count} missing")

    else:
        print("No repositories were retrieved.")