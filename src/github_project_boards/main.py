from .cli import build_parser
from .exporters import export_items_csv
from .github_api import fetch_project_items


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    items = fetch_project_items(
        token=args.token,
        owner=args.owner,
        project_number=args.project_number,
        max_items=args.max_items,
        issue_type=args.issue_type,
    )
    export_items_csv(items, args.output)
    print(f"Exported {len(items)} items to {args.output}")


if __name__ == "__main__":
    main()
