# Test-Task roadmap

Last reviewed: 2026-08-27

## Project direction

The repository contains a Scrapy parser for Alkoteka product data using the site's internal API and a fixed Krasnodar region identifier. It appears to be a completed test task; the default direction is maintenance and reproducibility, not unapproved product expansion.

## Priorities

1. **Repository hygiene** — stop tracking local virtual environments, add root ignore rules, and define the canonical project root. History rewriting is a separate owner decision.
2. **Reproducible environment** — document the supported Python/Scrapy versions and install dependencies into a clean environment.
3. **Continuous verification** — run unit, structure, and output-contract tests in CI.
4. **Upstream contract resilience** — add saved API fixtures for pagination, missing fields, empty results, and error responses so upstream drift is visible.
5. **Runtime configuration** — pass category URLs, region, proxy configuration, throttling, and output destination through documented arguments or environment configuration.
6. **Operational acceptance, if adopted** — define completeness metrics, retry behavior, run summaries, and a verified output artifact before calling a scrape successful.

## Decision gate

After hygiene and CI, the owner should choose either `maintenance/archive` for the test task or a supported data-collection product with an explicit legal, operational, and data-quality scope.
