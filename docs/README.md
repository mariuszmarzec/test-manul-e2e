# Manul E2E test documentation

This repository contains multiple Python test areas. The MCP E2E harness is
separate from the legacy/example library and from the standalone Manul E2E
suite; keep their setup and verification claims distinct.

## Test areas

- [MCP E2E harness](../mcp-e2e/README.md) — service matrix for Caracal RAG,
  Todo Desktop local MCP, and the Fiteo backend MCP; offline contract tests and
  optional read-only live smoke checks.
- [MCP E2E fixtures](../mcp-e2e/fixtures/) — secret-free service contract data.
- [MCP E2E scripts](../mcp-e2e/scripts/) — smoke client and support scripts.
- [MCP E2E tests](../mcp-e2e/tests/) — isolated protocol/contract tests.
- [Standalone Manul E2E tests](../standalone-manul-e2e/) — task routing,
  extraction, SDD workflow, PR watcher, and other standalone scenarios.
- [General tests](../tests/) — tests for the root Python package/examples.

## Verification boundaries

Read the suite-specific README before running tests. Offline tests do not
prove that a live MCP server, host integration, WSL bridge, or daemon workflow
works. Live smoke checks must follow the read-only and secret-handling rules in
`mcp-e2e/README.md`; do not run business mutations as part of a smoke test.

The root README currently describes a WebFrame-style Python library; do not
treat it as the specification for the MCP or standalone Manul E2E suites.
Update this index when test areas or their safety boundaries change.
