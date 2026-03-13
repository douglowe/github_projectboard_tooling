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
              ... on Issue { title url number state }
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
              ... on Issue { title url number state }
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


def fetch_project_items(
    token: str,
    owner: str,
    project_number: int,
    max_items: int = 500,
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
            items.append(
                {
                    "item_id": node.get("id", ""),
                    "content_type": content.get("__typename", ""),
                    "title": content.get("title", ""),
                    "url": content.get("url", ""),
                    "number": content.get("number", ""),
                    "state": content.get("state", ""),
                    "fields": _flatten_fields(field_nodes),
                }
            )
            if len(items) >= max_items:
                break

        if not page_info.get("hasNextPage"):
            break
        after = page_info.get("endCursor")

    return items
