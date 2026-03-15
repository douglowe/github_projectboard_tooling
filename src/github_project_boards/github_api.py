from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import Any, Dict, List, Optional


QUERY = """
query ProjectItems($owner: String!, $number: Int!, $after: String) {
  repositoryOwner(login: $owner) {
    __typename
    ... on Organization {
      projectV2(number: $number) {
        title
        items(first: 100, after: $after) {
          pageInfo { hasNextPage endCursor }
          nodes {
            id
            type
            fieldValues(first: 20) {
              nodes {
                ... on ProjectV2ItemFieldTextValue {
                  text
                  field { ... on ProjectV2FieldCommon { name } }
                }
                ... on ProjectV2ItemFieldNumberValue {
                  number
                  field { ... on ProjectV2FieldCommon { name } }
                }
                ... on ProjectV2ItemFieldDateValue {
                  date
                  field { ... on ProjectV2FieldCommon { name } }
                }
                ... on ProjectV2ItemFieldSingleSelectValue {
                  name
                  field { ... on ProjectV2FieldCommon { name } }
                }
              }
            }
            content {
              __typename
              ... on Issue { title url number state issueType { name } }
              ... on PullRequest { title url number state }
              ... on DraftIssue { title }
            }
          }
        }
      }
    }
    ... on User {
      projectV2(number: $number) {
        title
        items(first: 100, after: $after) {
          pageInfo { hasNextPage endCursor }
          nodes {
            id
            type
            fieldValues(first: 20) {
              nodes {
                ... on ProjectV2ItemFieldTextValue {
                  text
                  field { ... on ProjectV2FieldCommon { name } }
                }
                ... on ProjectV2ItemFieldNumberValue {
                  number
                  field { ... on ProjectV2FieldCommon { name } }
                }
                ... on ProjectV2ItemFieldDateValue {
                  date
                  field { ... on ProjectV2FieldCommon { name } }
                }
                ... on ProjectV2ItemFieldSingleSelectValue {
                  name
                  field { ... on ProjectV2FieldCommon { name } }
                }
              }
            }
            content {
              __typename
              ... on Issue { title url number state issueType { name } }
              ... on PullRequest { title url number state }
              ... on DraftIssue { title }
            }
          }
        }
      }
    }
  }
}
"""


SUB_ISSUES_QUERY = """
query SubIssues(
  $owner: String!, $repo: String!, $number: Int!, $after: String
) {
  repository(owner: $owner, name: $repo) {
    issue(number: $number) {
      title
      state
      assignees(first: 20) {
        nodes { login }
      }
      subIssues(first: 100, after: $after) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          title
          url
          number
          state
          issueType { name }
          assignees(first: 20) {
            nodes { login }
          }
          repository {
            name
            owner { login }
          }
        }
      }
    }
  }
}
"""


def _run_graphql_query(
    query: str,
    variables: Dict[str, Any],
    token: str,
) -> Dict[str, Any]:
    if shutil.which("gh") is None:
        raise RuntimeError(
            "GitHub CLI 'gh' is not installed or not on PATH. "
            "Install it and run 'gh auth login', or pass a token with --token."
        )

    command = [
        "gh",
        "api",
        "graphql",
        "-f",
        f"query={query}",
    ]
    for key, value in variables.items():
        if value is None:
            continue
        command.extend(["-F", f"{key}={value}"])

    env = os.environ.copy()
    if token:
        env["GH_TOKEN"] = token

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )
    if result.returncode != 0:
        stderr = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(
            "gh api graphql failed. Ensure 'gh auth login' is complete or "
            "pass --token. "
            f"Details: {stderr}"
        )

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("gh returned invalid JSON output.") from exc


def _flatten_fields(field_nodes: List[Dict[str, Any]]) -> Dict[str, str]:
    result: Dict[str, str] = {}
    for node in field_nodes or []:
        field_name = ((node.get("field") or {}).get("name") or "").strip()
        if not field_name:
            continue
        value = node.get("text")
        if value is None:
            value = node.get("number")
        if value is None:
            value = node.get("date")
        if value is None:
            value = node.get("name")
        result[field_name] = "" if value is None else str(value)
    return result


def _flatten_assignees(assignee_nodes: List[Dict[str, Any]]) -> str:
    assignees: List[str] = []
    for node in assignee_nodes or []:
        login = str(node.get("login") or "").strip()
        if login:
            assignees.append(login)
    return ", ".join(assignees)


def _extract_project(payload: Dict[str, Any], owner: str) -> Dict[str, Any]:
    repo_owner = ((payload.get("data") or {}).get("repositoryOwner") or {})
    if not repo_owner:
        raise RuntimeError(
            f"Owner '{owner}' was not found. Check --owner spelling."
        )

    project = repo_owner.get("projectV2")
    if not project:
        raise RuntimeError(
            "Project was not found or not visible to the token. "
            "Check --project-number and ensure token has project access."
        )
    return project


def _matches_issue_type(item: Dict[str, Any], issue_type: str) -> bool:
    wanted = issue_type.strip().casefold()
    if not wanted:
        return True

    content_type = str(item.get("content_type", "")).strip().casefold()
    if content_type == wanted:
        return True

    issue_type = str(item.get("issue_type", "")).strip().casefold()
    if issue_type == wanted:
        return True

    fields = item.get("fields") or {}
    if not isinstance(fields, dict):
        return False

    for key, value in fields.items():
        key_norm = str(key).strip().casefold()
        if key_norm in {"type", "issue type"}:
            if str(value).strip().casefold() == wanted:
                return True

    return False


def fetch_project_items(
    token: str,
    owner: str,
    project_number: int,
    max_items: int = 500,
    issue_type: str = "",
) -> List[Dict[str, Any]]:
    if not owner:
        raise ValueError("Missing owner. Set GITHUB_OWNER or pass --owner.")

    items: List[Dict[str, Any]] = []
    after: Optional[str] = None

    while len(items) < max_items:
        variables = {"owner": owner, "number": project_number, "after": after}
        payload = _run_graphql_query(QUERY, variables, token)

        if payload.get("errors"):
            raise RuntimeError(
                "GitHub API error. This is often caused by missing scopes "
                "(read:project, and org/SSO authorization for org projects). "
                f"Details: {payload['errors']}"
            )

        project = _extract_project(payload, owner)
        node_items = ((project.get("items") or {}).get("nodes") or [])
        page_info = ((project.get("items") or {}).get("pageInfo") or {})

        for node in node_items:
            content = node.get("content") or {}
            field_nodes = ((node.get("fieldValues") or {}).get("nodes") or [])
            item = {
                "item_id": node.get("id", ""),
                "type": node.get("type", ""),
                "issue_type": (
                    (content.get("issueType") or {}).get("name") or ""
                ),
                "content_type": content.get("__typename", ""),
                "title": content.get("title", ""),
                "url": content.get("url", ""),
                "number": content.get("number", ""),
                "state": content.get("state", ""),
                "fields": _flatten_fields(field_nodes),
            }

            if _matches_issue_type(item, issue_type):
                items.append(item)
                if len(items) >= max_items:
                    break

        if not page_info.get("hasNextPage"):
            break
        after = page_info.get("endCursor")

    return items


def fetch_sub_issues(
    token: str,
    owner: str,
    repo: str,
    issue_number: int,
    exclude_closed: bool = False,
) -> List[Dict[str, Any]]:
    """BFS-fetch all sub-issues recursively for a given issue."""
    results: List[Dict[str, Any]] = []
    visited: set[tuple[str, str, int]] = set()
    # Queue entries: (owner, repo, issue_number, child_depth)
    queue: List[tuple[str, str, int, int]] = [
        (owner, repo, issue_number, 1)
    ]

    while queue:
        parent_owner, parent_repo, parent_number, depth = queue.pop(0)
        parent_key = (parent_owner, parent_repo, parent_number)
        if parent_key in visited:
            continue
        visited.add(parent_key)

        after: Optional[str] = None
        while True:
            variables: Dict[str, Any] = {
                "owner": parent_owner,
                "repo": parent_repo,
                "number": parent_number,
                "after": after,
            }
            payload = _run_graphql_query(
                SUB_ISSUES_QUERY, variables, token
            )

            if payload.get("errors"):
                raise RuntimeError(
                    "GitHub API error fetching sub-issues. "
                    f"Details: {payload['errors']}"
                )

            repo_data = (
                (payload.get("data") or {}).get("repository") or {}
            )
            issue = repo_data.get("issue")
            if not issue:
                break

            parent_title = issue.get("title", "")
            parent_state = issue.get("state", "")
            parent_assignees = _flatten_assignees(
              ((issue.get("assignees") or {}).get("nodes") or [])
            )
            sub_data = issue.get("subIssues") or {}
            nodes = sub_data.get("nodes") or []
            page_info = sub_data.get("pageInfo") or {}

            for node in nodes:
                child_number = node.get("number")
                child_repo_data = node.get("repository") or {}
                child_owner = (
                    (child_repo_data.get("owner") or {}).get("login")
                    or ""
                )
                child_repo = child_repo_data.get("name") or ""
                child_state = node.get("state", "")

                if exclude_closed and child_state == "CLOSED":
                    continue

                results.append(
                    {
                        "depth": depth,
                        "parent_owner": parent_owner,
                        "parent_repo": parent_repo,
                        "parent_number": parent_number,
                        "parent_title": parent_title,
                        "parent_state": parent_state,
                        "parent_assignees": parent_assignees,
                        "owner": child_owner,
                        "repo": child_repo,
                        "number": child_number,
                        "title": node.get("title", ""),
                        "url": node.get("url", ""),
                        "state": node.get("state", ""),
                        "assignees": _flatten_assignees(
                          ((node.get("assignees") or {}).get("nodes") or [])
                        ),
                        "issue_type": (
                            (node.get("issueType") or {}).get("name")
                            or ""
                        ),
                    }
                )
                if (
                    isinstance(child_number, int)
                    and child_owner
                    and child_repo
                    and (child_owner, child_repo, child_number)
                    not in visited
                ):
                    queue.append(
                        (child_owner, child_repo, child_number, depth + 1)
                    )

            if not page_info.get("hasNextPage"):
                break
            after = page_info.get("endCursor")

    return results
