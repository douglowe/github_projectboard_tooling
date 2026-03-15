# GitHub Project Boards Data Collector

Python CLI toolkit for collecting GitHub Projects (ProjectV2) item data and recursively mapping issue hierarchies, with CSV and Mermaid exports.

This is intended to complement, rather than replace, GitHub project boards: providing an ephemeral graphical summary for navigating nested sub-issues.

## Requirements

- Python 3.10+
- [GitHub CLI `gh`](https://cli.github.com/)
- A GitHub login in `gh auth login`, or a GitHub personal access token with project read permissions.
  - Note: I use `gh auth login` with an SSH token with the scopes: 'admin:public_key', 'gist', 'read:org', 'read:project', 'repo'


## Quick Start

1. Create and activate a virtual environment.
2. Install the project:

```bash
pip install .
```

3. Authenticate with GitHub CLI:

```bash
gh auth login
```

4. **[Optional]** Copy `.env.example` to `.env` and update values.

5. Run the collector:

```bash
gh-project-collect --owner YOUR_OWNER --project-number 1
```

Output CSV defaults to `./data/project_items.csv` (or `EXPORT_PATH` from `.env`).

If `--token` or `GITHUB_TOKEN` is provided, the script passes it through `GH_TOKEN` to `gh` for the request.

## Project-Collect CLI

```bash
gh-project-collect --help
```

Common options:

- `--owner`: Organization or user login that owns the project.
- `--project-number`: ProjectV2 number.
- `--output`: CSV output path.
- `--max-items`: Max number of items to retrieve.
- `--issue-type`: Filter by type (case-insensitive). Matches item content type (`Issue`, `PullRequest`, `DraftIssue`) or project fields named `Type`/`Issue Type`.

Environment variables:

- `ISSUE_TYPE`: Default value for `--issue-type`.

## Sub-Issues CLI

The project also includes a recursive sub-issue collector:

```bash
gh-sub-issues --owner YOUR_OWNER --repo YOUR_REPO --issue 324 --output ./data/sub_issues.csv
```

To also generate a Mermaid hierarchy diagram:

```bash
gh-sub-issues --owner YOUR_OWNER --repo YOUR_REPO --issue 324 --output ./data/sub_issues.csv --mermaid-output ./data/sub_issues.mmd
```

It fetches all sub-issues recursively, including sub-issues that live in different repositories or organizations.

Common options:

- `--owner`: Owner of the root issue repository.
- `--repo`: Repository name of the root issue.
- `--issue`: Root issue number to traverse from.
- `--output`: CSV output path (default `./data/sub_issues.csv`).
- `--mermaid-output`: Optional path for Mermaid hierarchy output.
- `--exclude-closed`: When set, issues with state `CLOSED` are omitted from results and not recursed into.

Sub-issues CSV columns:

- `depth`: Nesting level from the root issue (1 = direct child).
- `parent_owner`: Owner of the parent issue repository.
- `parent_repo`: Repository of the parent issue.
- `parent_number`: Parent issue number.
- `parent_title`: Parent issue title.
- `parent_state`: Parent issue status.
- `parent_assignees`: Parent issue assignees.
- `owner`: Owner of the sub-issue repository.
- `repo`: Repository of the sub-issue.
- `number`: Sub-issue number.
- `title`: Sub-issue title.
- `url`: Sub-issue URL.
- `state`: Sub-issue state.
- `assignees`: Comma-separated assignee logins.
- `issue_type`: GitHub Issue Type name (for example Epic, Bug, Task).

Mermaid output:

- Output format is Mermaid `graph LR`.
- Nodes are labeled with title, repository/issue number, status, and assignee.
- Nodes include clickable links to the GitHub issue.
- Edges represent parent issue -> sub-issue relationships.

## Notes

- The script uses `repositoryOwner(login: ...)`, so the same owner argument works for user and organization projects.
- Field values are flattened into a single text column in CSV.

## Copyright

Copyright (2026) Douglas Lowe, University of Manchester

## Acknowledgements

The vast majority of this code has been written using Github CoPilot. All mistakes / questionable design choices are my own.