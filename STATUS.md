# Test-Task status

Last updated: 2026-08-27

## Current state

- The Scrapy spider reads category URLs, calls the product API for Krasnodar, follows pagination, and maps products into the documented JSON schema.
- Unit and integration tests are present. During the 2026-08-27 documentation audit, the bundled environment reported `12 passed, 14 subtests passed`.
- The repository tracks 7,404 files; 4,752 tracked paths are under virtual-environment directories.
- No root `.gitignore`, CI workflow, or remote-synchronized plan existed before this branch.

## Readiness

| Area | State | Evidence / next gate |
|---|---|---|
| Parser implementation | Present | Spider, middleware, schema, and pagination code exist |
| Local tests | Passing in audited bundled environment | Re-run from a clean declared environment |
| Repository hygiene | Blocked | Remove tracked environments in a dedicated reviewed change |
| Supported operation | Undecided | Owner must choose maintenance/archive or product scope |

## Active plan

See `docs/plans/active/repository-hygiene.md`.
