# Copilot Instructions for This Established Project

This repository is already scaffolded and in active use. Work within the existing structure and avoid any project-creation workflow.

## Project Scope

- Python package for collecting GitHub ProjectV2 data and recursive sub-issue hierarchies.
- Main package location: src/github_project_boards.
- Primary CLIs:
  - gh-project-collect -> github_project_boards.project_collect_main:main
  - gh-sub-issues -> github_project_boards.sub_issues_main:main

## Operating Rules

- Do not scaffold a new project or create a new root folder.
- Use minimal, targeted edits; preserve existing behavior unless a change is requested.
- Keep Python formatting consistent with the codebase (4-space indentation).
- Prefer extending existing modules over introducing new abstractions.
- Avoid adding dependencies unless they are clearly justified by the request.

## Validation Expectations

- Run focused checks after changes, starting with CLI help smoke tests:
  - python -m src.github_project_boards.project_collect_main --help
  - python -m src.github_project_boards.sub_issues_main --help
- If a change affects exports, verify generated CSV or Mermaid output shape.
- Report any limitations (for example, missing local tools) clearly.

## Documentation Expectations

- Keep README.md aligned with actual CLI flags, entry points, and output fields.
- Update examples when behavior or defaults change.
- Keep this file current for maintenance workflows; no setup checklist or scaffolding steps.

## Change Strategy

- Clarify ambiguous requirements before broad refactors.
- Implement smallest viable change first, then iterate.
- When modifying GraphQL data shape, update all dependent layers:
  - query fields
  - transformation logic
  - exporters
  - README documentation
