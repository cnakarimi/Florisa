# PostgreSQL development migration blockers

## Checkout locking of nullable Bloom relationships

Status: open. Recorded during local checkpoint preparation on 2026-11-27.

`api/orders/services.py` loads both explicitly selected and legacy fallback
cut-flower variants with `select_related("bloom")`, then applies an unrestricted
`select_for_update()` during checkout. `CutFlowerVariant.bloom` is nullable.
Compiling this queryset with Django's PostgreSQL backend produces a
`LEFT OUTER JOIN` to Bloom followed by `FOR UPDATE`. PostgreSQL does not permit
locking the nullable side of that outer join.

Before switching development checkout to PostgreSQL, review the intended lock
scope and Bloom update semantics, then validate the chosen solution against a
dedicated PostgreSQL test database. Explicit variant-only locking with
`select_for_update(of=("self",))` is a candidate, not an implemented fix.
SQLite tests cannot verify PostgreSQL row locking or concurrency behavior.
No PostgreSQL connection or locking fix was made during this checkpoint.

## Preservation requirements

- Keep the existing products 0020–0024 and orders 0004 migration files unchanged.
- Products 0023 deliberately has no reverse data migration. Preserve a verified
  SQLite backup and the associated uploaded media before any database transfer.
- Keep Product, Bloom and variant IDs, commercial values and order snapshots
  when planning the transfer. A Bloom color match is not an existing variant FK.
- Use separate local/test databases; this document does not authorize production
  changes or applying migrations to production.
