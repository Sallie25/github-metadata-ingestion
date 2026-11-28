from github_ingestion.load import create_pipeline_run

run_id = create_pipeline_run()

print("Pipeline run created successfully!")
print(f"Run ID: {run_id}")