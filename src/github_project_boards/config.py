import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass
class AppConfig:
    token: str
    owner: str
    project_number: int
    export_path: str
    max_items: int
    issue_type: str


def load_config() -> AppConfig:
    load_dotenv()
    token = os.getenv("GITHUB_TOKEN", "").strip()
    owner = os.getenv("GITHUB_OWNER", "").strip()
    project_number = int(os.getenv("GITHUB_PROJECT_NUMBER", "1"))
    export_path = os.getenv("EXPORT_PATH", "./data/project_items.csv").strip()
    max_items = int(os.getenv("MAX_ITEMS", "500"))
    issue_type = os.getenv("ISSUE_TYPE", "").strip()
    return AppConfig(
        token=token,
        owner=owner,
        project_number=project_number,
        export_path=export_path,
        max_items=max_items,
        issue_type=issue_type,
    )
