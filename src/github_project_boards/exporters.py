import csv
import os
from typing import Any, Dict, Iterable


def _fields_to_text(fields: Dict[str, Any]) -> str:
    parts = []
    for key in sorted(fields.keys()):
        parts.append(f"{key}={fields[key]}")
    return "; ".join(parts)


def export_items_csv(
    items: Iterable[Dict[str, Any]], output_path: str
) -> None:
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    columns = [
        "item_id",
        "type",
        "issue_type",
        "content_type",
        "title",
        "url",
        "number",
        "state",
        "fields",
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for item in items:
            row = dict(item)
            row["fields"] = _fields_to_text(item.get("fields", {}))
            writer.writerow(row)


def export_sub_issues_csv(
    items: Iterable[Dict[str, Any]], output_path: str
) -> None:
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    columns = [
        "depth",
        "parent_owner",
        "parent_repo",
        "parent_number",
        "owner",
        "repo",
        "number",
        "title",
        "url",
        "state",
        "issue_type",
    ]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for item in items:
            writer.writerow(item)


def _mermaid_label(owner: str, repo: str, number: Any, title: str) -> str:
    base = f"{owner}/{repo}#{number}"
    if title:
        base = f"{base}: {title}"
    return base.replace('"', "'")


def export_sub_issues_mermaid(
    items: Iterable[Dict[str, Any]],
    root_owner: str,
    root_repo: str,
    root_issue: int,
    output_path: str,
) -> None:
    rows = [dict(item) for item in items]
    node_ids: Dict[tuple[str, str, Any], str] = {}
    labels: Dict[tuple[str, str, Any], str] = {}

    def _node_id(key: tuple[str, str, Any]) -> str:
        if key not in node_ids:
            node_ids[key] = f"n{len(node_ids)}"
        return node_ids[key]

    root_key = (root_owner, root_repo, root_issue)
    labels[root_key] = f"{root_owner}/{root_repo}#{root_issue}"

    for row in rows:
        parent_key = (
            str(row.get("parent_owner", "")),
            str(row.get("parent_repo", "")),
            row.get("parent_number", ""),
        )
        child_key = (
            str(row.get("owner", "")),
            str(row.get("repo", "")),
            row.get("number", ""),
        )

        if parent_key not in labels:
            labels[parent_key] = _mermaid_label(
                parent_key[0],
                parent_key[1],
                parent_key[2],
                "",
            )

        child_title = str(row.get("title", ""))
        labels[child_key] = _mermaid_label(
            child_key[0],
            child_key[1],
            child_key[2],
            child_title,
        )

        _node_id(parent_key)
        _node_id(child_key)

    if root_key not in node_ids:
        _node_id(root_key)

    lines = ["graph LR"]
    for key, node_id in node_ids.items():
        lines.append(f'    {node_id}["{labels.get(key, "")}"]')

    for row in rows:
        parent_key = (
            str(row.get("parent_owner", "")),
            str(row.get("parent_repo", "")),
            row.get("parent_number", ""),
        )
        child_key = (
            str(row.get("owner", "")),
            str(row.get("repo", "")),
            row.get("number", ""),
        )
        lines.append(f"    {_node_id(parent_key)} --> {_node_id(child_key)}")

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
