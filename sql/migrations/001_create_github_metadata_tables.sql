
-- ============================================================
-- Migration: 001_create_github_metadata_tables.sql
-- Purpose: Create the core GitHub metadata ingestion tables.
-- ============================================================

-- 1. Track every pipeline execution.
CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    -- DEFAULT NOW(): records when the row is created, not necessarily the exact moment the Airflow DAG began executing.
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), 
    finished_at TIMESTAMPTZ,
    status VARCHAR(20) NOT NULL DEFAULT 'running'
        CHECK (status IN ('running', 'success', 'failed', 'partial')),
    organizations TEXT[] NOT NULL DEFAULT '{}',
    fetched_count INTEGER NOT NULL DEFAULT 0,
    validated_count INTEGER NOT NULL DEFAULT 0,
    loaded_count INTEGER NOT NULL DEFAULT 0,
    quarantined_count INTEGER NOT NULL DEFAULT 0,
    error_message TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);

-- 2. Store validated GitHub repository metadata.
CREATE TABLE IF NOT EXISTS github_repos (
    id BIGINT PRIMARY KEY,
    node_id TEXT,
    name TEXT NOT NULL,
    full_name TEXT NOT NULL UNIQUE,
    owner_login TEXT NOT NULL,
    owner_id BIGINT,
    owner_node_id TEXT,
    owner_type TEXT,
    description TEXT,
    private BOOLEAN NOT NULL DEFAULT FALSE,
    fork BOOLEAN NOT NULL DEFAULT FALSE,
    html_url TEXT,
    homepage TEXT,
    language TEXT,
    visibility TEXT,
    archived BOOLEAN NOT NULL DEFAULT FALSE,
    disabled BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    pushed_at TIMESTAMPTZ,
    stargazers_count BIGINT NOT NULL DEFAULT 0,
    watchers_count BIGINT NOT NULL DEFAULT 0,
    forks_count BIGINT NOT NULL DEFAULT 0,
    open_issues_count BIGINT NOT NULL DEFAULT 0,
    size BIGINT NOT NULL DEFAULT 0,
    default_branch TEXT,
    topics TEXT[],
    license_key TEXT,
    license_name TEXT,
    license_spdx_id TEXT,
    raw_payload JSONB NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. Store invalid records and their validation errors.
CREATE TABLE IF NOT EXISTS github_repos_quarantine (
    quarantine_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    github_repo_id BIGINT,
    full_name TEXT,
    organization TEXT NOT NULL,
    raw_payload JSONB NOT NULL,
    validation_errors JSONB NOT NULL,
    pipeline_run_id UUID NOT NULL
        REFERENCES pipeline_runs(run_id),
    quarantined_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. Add indexes for common lookup and reporting operations.
CREATE INDEX IF NOT EXISTS idx_github_repos_owner
    ON github_repos(owner_login);

CREATE INDEX IF NOT EXISTS idx_github_repos_updated_at
    ON github_repos(updated_at);

CREATE INDEX IF NOT EXISTS idx_quarantine_pipeline_run
    ON github_repos_quarantine(pipeline_run_id);

CREATE INDEX IF NOT EXISTS idx_pipeline_runs_started_at
    ON pipeline_runs(started_at);