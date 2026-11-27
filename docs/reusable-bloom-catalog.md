# Product-owned reusable Blooms

The existing Product model with product_type=cut_flower (CutFlower proxy admin) is the sole parent identity. No standalone Flower model or Flower selector remains.

Bloom owns its parent cut-flower Product, color and one validated image. It has no commercial data. Parent choices are restricted with limit_choices_to and checked on model save, including ordinary non-admin ORM writes. A parent with referenced Blooms cannot be deleted (PROTECT). A Bloom used by sale variants cannot be deleted. Changing a Bloom parent while another product references it is rejected.

CutFlowerVariant owns Bloom, price, stock, active status, length, grade and stems per sale unit. Bloom must belong to that exact product; duplicate selection is database constrained. Product and details retain the existing shared fields. Legacy variants without a Bloom remain purchasable. Selected Bloom determines color/image; the compatibility flower_type response now derives from the existing product name. No frontend identity contract changes were needed: variant_id remains the purchase identity.

## Admin workflow

1. Create or edit داوودی in /admin/products/cutflower/. Save the product and shared details. There is no Flower selector.
2. Open /admin/products/bloom/add/. Select that existing cut-flower product, enter a color and upload one correct image. Repeat for each color.
3. Reopen the same cut-flower product. In existing sale-variant rows select its Blooms. Set price, stock, active status, stem length, grade and stems per unit.
4. Preserve existing variant rows/IDs when mapping legacy records. Do not delete/recreate variants. No gallery or name matching is used to infer images.

## Forward correction and local migration

Previously applied 0020–0022 were not rewritten. New 0023 adds and validates the Product mapping; 0024 removes the old relation and Flower model only after mapping succeeds. Mapping uses explicit details/variant references, never fuzzy names. Multiple products for one Flower, an undetermined Bloom parent, an invalid product type or colliding parent/color records abort before old relationships are removed. Restore from backup for rollback; mapping migration is deliberately irreversible.

Verified target on 2026-10-30: DEBUG-enabled api/db.sqlite3. Backup api/local-db-backups/pre-bloom-parent-correction-20261030-220759.sqlite3 passed integrity_check. Its adjacent JSON retains the inspected old mappings, including one unlinked Flower named داوودی. There were no Blooms and no product-to-Flower mappings to migrate. That unused Flower metadata is retained in the backup/snapshot; no product or variant was automatically mapped.

0023/0024 applied locally. All columns of 10 product records and six variants matched the pre-migration snapshot, including prices, stock, IDs, specifications and references. Zero order-item records existed. Existing uploaded file storage keys were untouched. No remote migration, commit, push or deployment occurred.

## Verification

Django system and migration drift checks passed. Products/orders: 130 tests, one skipped concurrency test. Migration tests cover unambiguous parent mapping with the same Bloom ID/storage key and rejection of multiple or undetermined parents. Frontend: 64 tests passed; TypeScript, ESLint and diff checks passed.

Edge browser checks used an isolated local database copy and synthetic records: Flower section absent; cut-flower section present; Bloom creation selects an existing product; no details Flower selector; per-variant lengths 60/40, grades premium/standard, sizes 20/10 saved; two Bloom images loaded; 2×20 + 3×10 = 70 stems; cart showed 40/30 stems and subtotal 500; checkout preview retained variant IDs and sizes with subtotal 500. No order was placed. Screenshots and browser harnesses are in docs/bloom-verification. Servers were stopped after checks. Arrangement functionality was not changed.
