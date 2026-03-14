# GitHub Project Boards Data Collector

Small Python CLI for collecting item data from GitHub Projects (ProjectV2) using the GitHub CLI and exporting it to CSV.

## Requirements

- Python 3.10+
- GitHub CLI `gh`
- A GitHub login in `gh auth login`, or a GitHub personal access token with project read permissions

## Quick Start

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Authenticate with GitHub CLI:

```bash
gh auth login
```

4. Copy `.env.example` to `.env` and update values.

5. Run the collector:

```bash
python -m src.github_project_boards.main --owner YOUR_OWNER --project-number 1
```

Output CSV defaults to `./data/project_items.csv` (or `EXPORT_PATH` from `.env`).

If `--token` or `GITHUB_TOKEN` is provided, the script passes it through `GH_TOKEN` to `gh` for the request.

## CLI Usage

```bash
python -m src.github_project_boards.main --help
```

Common options:

- `--owner`: Organization or user login that owns the project.
- `--project-number`: ProjectV2 number.
- `--output`: CSV output path.
- `--max-items`: Max number of items to retrieve.
- `--issue-type`: Filter by type (case-insensitive). Matches item content type (`Issue`, `PullRequest`, `DraftIssue`) or project fields named `Type`/`Issue Type`.

Environment variables:

- `ISSUE_TYPE`: Default value for `--issue-type`.

## Notes

- The script uses `repositoryOwner(login: ...)`, so the same owner argument works for user and organization projects.
- Field values are flattened into a single text column in CSV.
