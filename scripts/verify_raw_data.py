import json
from pathlib import Path


def load_repositories(organization):
    raw_data_directory = Path("data/raw")

    file_path = raw_data_directory / f"{organization}_repositories.json"

    with open(file_path, "r", encoding="utf-8") as file:
        repositories = json.load(file)

    return repositories


def verify_raw_data():
    organizations = ["stripe", "shopify", "microsoft"]

    for organization in organizations:
        repositories = load_repositories(organization)

        print(
            f"{organization}: "
            f"{len(repositories)} repositories loaded"
        )

        if repositories:
            print(f"First repository: {repositories[0]['full_name']}")


if __name__ == "__main__":
    verify_raw_data()