import argparse

from .config import load_config


def build_parser() -> argparse.ArgumentParser:
    cfg = load_config()
    parser = argparse.ArgumentParser(
        prog="gh-project-collect",
        description="Fetch GitHub ProjectV2 board items and export CSV.",
    )
    parser.add_argument(
        "--token",
        default=cfg.token,
        help="GitHub token (or set GITHUB_TOKEN)",
    )
    parser.add_argument(
        "--owner",
        default=cfg.owner,
        help="Organization/user login owning the project",
    )
    parser.add_argument(
        "--project-number",
        type=int,
        default=cfg.project_number,
        help="ProjectV2 number",
    )
    parser.add_argument(
        "--output",
        default=cfg.export_path,
        help="CSV output path",
    )
    parser.add_argument(
        "--max-items",
        type=int,
        default=cfg.max_items,
        help="Maximum items to fetch",
    )
    parser.add_argument(
        "--issue-type",
        default=cfg.issue_type,
        help=(
            "Filter items by type (case-insensitive). Matches content type "
            "(Issue/PullRequest/DraftIssue) or project fields 'Type'/'Issue Type'."
        ),
    )
    return parser
