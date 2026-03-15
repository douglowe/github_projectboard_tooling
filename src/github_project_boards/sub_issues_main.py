import argparse

from .config import load_config
from .exporters import export_sub_issues_csv, export_sub_issues_mermaid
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
    parser.add_argument(
        "--mermaid-output",
        default="",
        help="Optional Mermaid output path for hierarchy chart",
    )
    parser.add_argument(
        "--exclude-closed",
        action="store_true",
        default=False,
        help="Exclude issues with state CLOSED from results and recursion",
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
        exclude_closed=args.exclude_closed,
    )
    export_sub_issues_csv(items, args.output)
    print(f"Exported {len(items)} sub-issues to {args.output}")

    if args.mermaid_output:
        export_sub_issues_mermaid(
            items=items,
            root_owner=args.owner,
            root_repo=args.repo,
            root_issue=args.issue,
            output_path=args.mermaid_output,
        )
        print(
            "Exported Mermaid hierarchy to "
            f"{args.mermaid_output}"
        )


if __name__ == "__main__":
    main()
