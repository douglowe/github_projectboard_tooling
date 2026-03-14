import argparse

from .config import load_config
from .exporters import export_sub_issues_csv
from .github_api import fetch_sub_issues


def _build_parser() -> argparse.ArgumentParser:
    cfg = load_config()
    parser = argparse.ArgumentParser(
        prog="gh-sub-issues",
        description=(
            "Recursively fetch all sub-issues for a GitHub issue "
            "and export to CSV."
        ),
    )
    parser.add_argument(
        "--token",
        default=cfg.token,
        help="GitHub token (or set GITHUB_TOKEN)",
    )
    parser.add_argument(
        "--owner",
        required=True,
        help="Organization/user login owning the repository",
    )
    parser.add_argument(
        "--repo",
        required=True,
        help="Repository name",
    )
    parser.add_argument(
        "--issue",
        type=int,
        required=True,
        help="Issue number to fetch sub-issues for",
    )
    parser.add_argument(
        "--output",
        default="./data/sub_issues.csv",
        help="CSV output path",
    )
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    items = fetch_sub_issues(
        token=args.token,
        owner=args.owner,
        repo=args.repo,
        issue_number=args.issue,
    )
    export_sub_issues_csv(items, args.output)
    print(f"Exported {len(items)} sub-issues to {args.output}")


if __name__ == "__main__":
    main()
