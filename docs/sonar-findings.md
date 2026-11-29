# SonarCloud Findings — sqe-library-management

## Summary by Severity
| Severity | Count |
|----------|-------|
| Blocker  | 0 |
| Critical | 2 |
| Major    | 3 |
| Minor    | 3 |
| Info     | 0 |

## Top 8 Issues

| # | Rule | File:Line | Severity | Risk (in my own words) |
|---|------|-----------|----------|------------------------|
| 1 | python:S4507 | src/webapp/app.py:42 | Critical | Hardcoded debug=True exposes an interactive debugger in production, letting attackers run code. |
| 2 | python:S4507 | src/api/app.py:177 | Critical | Flask debug mode must come from config, not source; otherwise stack traces leak. |
| 3 | python:S4502 | src/api/app.py:55 | Major | CSRF protection missing; documented as NOSONAR because the API is stateless with no cookies. |
| 4 | (argument injection) | scripts/run_wait_experiment.py:20 | Major | Raw CLI args forwarded to subprocess allow command injection; fixed by whitelisting. |
| 5 | python:S1192 | src/library/library.py | Minor | Duplicated string literals make future edits error-prone. |
| 6 | python:S3776 | src/library/library.py | Minor | Overly complex function is hard to reason about safely. |
| 7 | python:S1481 | (fill from Issues tab) | Minor | Unused variable signals incomplete logic. |
| 8 | python:S1066 | (fill from Issues tab) | Minor | Collapsible if reduces readability. |