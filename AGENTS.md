# Agent instructions

## Project documentation
- Start with [docs/README.md](docs/README.md), then read the README for the
  specific test suite you are changing.
- Keep MCP service contracts, authentication boundaries, live-smoke safety
  rules, test phases, and Manul-specific E2E scenarios synchronized with tests.
- Never put credentials, endpoint secrets, or real user data into fixtures,
  logs, documentation examples, or CI artifacts.
- Keep live tests read-only unless a separately reviewed dedicated test-account
  CRUD suite provides strict cleanup isolation.

## Soft documentation sync
For every test or harness change, check whether the documented setup, service
matrix, assertions, safety boundary, or verification status changed. Update
the affected docs in the same change. Test refactors that preserve the contract
do not need doc churn; state why in the completion summary. Never claim a live
service was verified by an offline test.

Before finishing, report exact tests/verification and documentation paths
changed (or why no update was required).
