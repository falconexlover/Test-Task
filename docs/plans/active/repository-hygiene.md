# Repository hygiene and reproducibility

Status: proposed

Owner: unassigned
Updated: 2026-08-27

## Goal

Produce a small, clean checkout whose parser and tests can be reproduced without committed local environments.

## Scope

- Decide whether `alkoteka_parser/` remains the project root or is promoted to repository root.
- Remove tracked `venv/` directories from the index without changing parser behavior.
- Add ignore rules and a clean-environment install/test procedure.
- Add CI for the current unit, structure, and format tests.

## Acceptance

- A fresh clone contains no tracked virtual environment, cache, local credentials, or generated scrape output.
- Dependencies install successfully using only committed declarations.
- The existing tests pass in CI.
- Repository history cleanup, if desired, is approved and handled separately because it rewrites shared history.
