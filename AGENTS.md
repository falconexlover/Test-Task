# Repository planning

- `ROADMAP.md` and `STATUS.md` are the remote-synchronized source of truth for planned and current work.
- Before non-trivial development, record scope, acceptance criteria, dependencies, and blockers in `docs/plans/active/` on the working branch.
- Update status with the same pull request as implementation; keep secrets, proxy credentials, and generated data out of plans.
- Do not treat a local virtual environment or a successful one-off scrape as release evidence.
