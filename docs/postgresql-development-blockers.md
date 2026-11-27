# PostgreSQL development migration blockers

## Checkout locking of nullable Bloom relationships

Status: resolved and validated locally on 2026-11-28.

Both explicit and legacy fallback variant queries join nullable Bloom metadata.
Unrestricted `FOR UPDATE` tries to lock the nullable side of that outer join,
which PostgreSQL rejects. Both queries now use
`select_for_update(of=("self",))` to lock only inventory-bearing variant rows.

Checkout remains atomic. User/address, Product, PlantPotAssignment and shared
Pot locks are retained, with inventory validation and decrements inside the same
transaction. Bloom contains display metadata rather than inventory; it is read
with the variant for the order snapshot and does not require an inventory lock.
This does not serialize independent administrator edits to Bloom metadata.

Regression coverage exercises explicit and implicit selection with null and
populated Blooms. PostgreSQL concurrency coverage races two customers for one
remaining variant unit and checks stock, order count and snapshot attributes.
Shared-pot concurrency coverage remains in place. All migration history is
unchanged. Tests use isolated databases and process-only configuration; the
normal SQLite database and florisa_dev are not migration targets.

## Preservation requirements

- Keep the existing products 0020Ã¢â‚¬â€œ0024 and orders 0004 migration files unchanged.
- Products 0023 deliberately has no reverse data migration. Preserve a verified
  SQLite backup and the associated uploaded media before any database transfer.
- Keep Product, Bloom and variant IDs, commercial values and order snapshots
  when planning the transfer. A Bloom color match is not an existing variant FK.
- Use separate local/test databases; this document does not authorize production
  changes or applying migrations to production.

## Local validation — 2026-11-28

- PostgreSQL 17: fresh forward migrations succeeded in a newly created disposable
  database; all 263 backend tests passed without skips, including migration
  executor tests and all three inventory concurrency tests.
- SQLite: fresh in-memory migrations succeeded; 263 tests ran successfully with
  three PostgreSQL-only concurrency tests skipped. Migration tests were included.
- Test settings were process-scoped. The main SQLite checksum matched its private
  checkpoint; florisa_dev still had zero public application tables afterward.
- The isolated PostgreSQL databases were retained for inspection, not reused as
  development databases. No existing database was dropped or populated.
- The existing OpenAPI duplicate QualityGradeEnum naming warning remains; it
  does not prevent schema generation or database compatibility.

Schema and tested checkout behavior are compatible with PostgreSQL. Data transfer
still needs a separate ID-preserving rehearsal, sequence reset, media-reference
verification and row/count/value reconciliation before migration is approved.
