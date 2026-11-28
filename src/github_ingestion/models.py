from datetime import datetime

from pydantic import BaseModel


class Owner(BaseModel):
    login: str
    id: int
    node_id: str
    type: str



class License(BaseModel):
    key: str
    name: str
    spdx_id: str | None = None



class Repository(BaseModel):
    id: int
    node_id: str
    name: str
    full_name: str
    private: bool
    owner: Owner
    html_url: str

    description: str | None = None
    fork: bool
    created_at: datetime
    updated_at: datetime
    pushed_at: datetime | None = None

    language: str | None = None
    homepage: str | None = None
    visibility: str
    license: License | None = None

    size: int
    stargazers_count: int
    watchers_count: int
    forks_count: int
    open_issues_count: int
    
    archived: bool
    disabled: bool
    default_branch: str
    topics: list[str]