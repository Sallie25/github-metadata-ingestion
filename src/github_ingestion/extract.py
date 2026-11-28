import os

import requests
from dotenv import load_dotenv

load_dotenv()


def get_repositories(organization):
    url = f"https://api.github.com/orgs/{organization}/repos"

    token = os.getenv('GITHUB_TOKEN')

    if not token:
        raise ValueError(
            "GITHUB_TOKEN is missing. Check your .env file."
        )

    # Authentication credentials that allows us to use the token
    # os.getenv("GITHUB_TOKEN") retrieves the token from .env.
    # Accept tells GitHub we expect its JSON API response.
    # Authorization sends our token securely as an authentication credential.
    # X-GitHub-Api-Version specifies the GitHub REST API version we're using.
    # Previously, GitHub received requests without authentication. Now it will recognize our token and apply the authenticated API rate limit.

    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    page = 1
    all_repositories = []


    while True:
        # Request a page from GitHub..
        response = requests.get(
            url,
            params={
                "per_page": 100,
                "page": page
            },
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        repositories = response.json() # convert the json response into a readable python object

        # Add all its repositories to all_repositories.
        all_repositories.extend(repositories)

        # Check whether the page contains fewer than 100 repositories
        # If yes, stop. Otherwise, move to the next page
        if len(repositories) < 100:
            break

        page = page + 1
        

    return all_repositories