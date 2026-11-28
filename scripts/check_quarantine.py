from github_ingestion.load import create_pipeline_run, load_quarantined_repositories

# Create a pipeline run to associate with this quarantine test.
run_id = create_pipeline_run()

# Create a deliberately invalid repository record.
invalid_repositories = [
    {
        "raw_payload": {
            "id": 123456789,
            "full_name": "stripe/invalid-test-repository"
        },
        "validation_errors": [
            {
                "field": "name",
                "message": "Field required"
            }
        ]
    }
]

# Store the invalid record in the quarantine table.
quarantined_count = load_quarantined_repositories(
    invalid_repositories,
    "stripe",
    run_id
)

print(f"Pipeline run ID: {run_id}")
print(f"Repositories quarantined: {quarantined_count}")