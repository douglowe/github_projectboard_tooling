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
