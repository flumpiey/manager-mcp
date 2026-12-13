# Changelog

All notable changes to this project are documented in this file.

## [Unreleased]

### Fixed

- Receipt and payment writes accept item-based lines (`Item`, `Qty`, unit price,
  `TaxCode`) and the related header fields (issue #3).

### Added

- `divisions` collection for `list_records` / `get_record`, with the
  `/division-form/{key}` single-record form. Transaction lines carry an
  optional `Division` field holding a division key, and there was previously
  no way to resolve one through the bridge - divisions were absent from the
  curated resource map. Read-only: divisions are setup data, so no
  `create_division` tool and no new write scope.
- Remote HTTP mode (`MANAGER_MCP_TRANSPORT=http`): Streamable HTTP with Google
  sign-in, an email allowlist that also requires a verified email, 24-hour
  tokens, a loopback default bind, a `/health` route and a non-root container
  image. HTTP client URL logging stays off so tokens never reach logs.
  Originally contributed in PR #4 by gregsteel.
- `search_line_items`: find sales and purchase invoices, quotes and orders by
  line description text, at most 50 documents per call (PR #4).
- `payment_rules` and `receipt_rules` list-only collections (PR #4).
- Every read-only tool declares the MCP `readOnlyHint` annotation (PR #4).

- `attach_receipt_to_purchase_invoice` (purchases scope): attaches base64 file
  content, at most 10 MB, to a purchase invoice through Manager's internal upload
  route, with a Manager user login from `MANAGER_UI_USERNAME` and
  `MANAGER_UI_PASSWORD`. Every upload passes the purchases write-scope check.
  The result is `unverified`, because Manager 26.8 cannot list attachments over
  its API. Originally contributed in PR #4 by gregsteel.

### Changed

- `issue_purchase_invoice`, `record_expense` (purchase invoice route) and
  `create_purchase_invoice` refuse a payload that is not a real invoice before
  posting it, with `precondition_failed` naming what is missing: `Supplier`,
  `IssueDate`, `Reference`, and at least one line with an `Account` and a
  numeric `PurchaseUnitPrice`. Manager 26.8 accepts an empty body with a 201
  and files a blank invoice dated 01/01/0001, so an exploratory empty call
  used to write to the books.

## [0.3.0] - 2026-11-27

### Removed

- `create_*` and `delete_*` tools for documents that task tools cover (sales and
  purchase invoices, sales and purchase quotes, receipts, payments,
  inter-account transfers, journal entries, expense claims). Use the task tools
  and `void_document`, or set the `raw` scope to restore them. `update_*` tools
  and CRUD for all other resources remain.

### Changed

- Remaining CRUD tools no longer carry the `[DEPRECATED in 0.2.0]` prefix.
- Every create and update now reads the record back. Resources without a known
  field list warn on any submitted field that Manager dropped (Manager 26.8
  returns 201 for unknown field names).

## [0.2.7] - 2026-10-29

### Added

- `automation` write/delete scope for custom buttons (API2 `/custom-buttons`,
  `/custom-button-form`) with field validation and persistence warnings.

### Changed

- Custom button paths are no longer globally denylisted; they require the
  `automation` scope instead. Custom field definition paths remain blocked.
- `record_customer_deposit` matches a bank/cash account named exactly
  "Customer deposits" (was: any name containing "deposit").
- `record_expense` raises when `via` names a route whose scope is missing,
  and rejects unknown `via` values.
- Write errors raise instead of returning `partial` with no key. A failed
  read-back after a save returns a warning with the saved key.

### Fixed

- `record_supplier_payment` sent `Payee=1` (customer) by default; now `2`.
- Supplier payments resolve Accounts payable from the chart of accounts first,
  and only reuse a past payment line that carries `AccountsPayableSupplier`.
- Record keys containing `.`, `..`, `%` or `\` path segments are rejected
  before any request.
- `server.json` and the mcpb manifest now carry the package version.

### Removed

- Unused API4 client helper (`MANAGER_API4_URL`, `MANAGER_BUSINESS_NAME`).
- One-off probe and smoke scripts under `scripts/`.

## [0.2.6] - 2026-08-03

### Fixed

- Claude Desktop runtime: use `uv tool run manager-mcp` in mcpb mcp_config.
  Claude maps `server.type: uv` to `uv.exe` and was running `uv manager-mcp`
  instead of `uvx manager-mcp`.

## [0.2.5] - 2026-08-03

### Fixed

- Claude Desktop extension install on Windows: drop manager-mcp from mcpb
  pyproject dependencies (install ran uv sync and failed on cffi without win
  wheels). Runtime still uses uvx; add mcpb/.mcpbignore for .venv and uv.lock.

## [0.2.4] - 2026-08-03

### Fixed

- Claude Desktop extension: migrate MCPB to manifest 0.4 / `uv` server type and drop
  system Python runtime check (uses `uvx`; only requires `uv` on PATH)

## [0.2.3] - 2026-08-03

### Added

- Claude Desktop extension pack (`mcpb.mcpb`) for one-click install via Claude Desktop
- Serena project config (`.serena/`) for symbol-aware agent editing

### Changed

- Refactor: reduce complexity from ponytail audit (-56 lines)

### Fixed

- CI: resolve ruff lint failures from refactor commit (F401, I001, E501)

## [0.2.0] - 2026-07-29

### Added

- 13 intent-shaped task tools replacing generated CRUD as the recommended write path
- Customer deposit workflow (`record_customer_deposit`, `issue_deposit_invoice`, `apply_deposit_to_invoice`)
- `PreconditionResult` pattern for structured setup guidance when instance preconditions fail
- `raw` escape-hatch scope restoring the full CRUD set for advanced use
- `server.json` for MCP Registry discoverability
- Explicit `[tool.hatch.build.targets.sdist]` include list
- Live sandbox integration test suite (`pytest -m integration`, `TEST_MANAGER_API_*` env vars)

### Changed

- `pyproject.toml` description reflects read-first with opt-in scoped writes
- `skills/manager-accounting/SKILL.md`: task tool guidance, deposit is-not-revenue statement
- `README.md`: task tool table, deposit docs, recommended scope config, migration notice

### Deprecated

- All per-resource CRUD `create_*` / `update_*` / `delete_*` tools except `create_customer` and `create_supplier`. Removal target: **0.3.0**.

## [0.1.1] - 2026-07-28

### Fixed

- Banking write hardening, persistence warnings, and scope registration fixes

## [0.1.0] - 2026-07-28

### Added

- Initial release: 10 read tools, 72 scoped CRUD write tools, denylist, agent skill
