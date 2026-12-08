import assert from "node:assert/strict";
import test from "node:test";
import { catalog } from "./catalog.ts";
import { displayPrice, editPrice, normalizePrice, parsePrice, savePrices, searchKey } from "./price-state.ts";

test("normalizes the three digit sets and parses pasted prices", () => {
  assert.equal(normalizePrice("۱۲٣٤56۰"), "1234560");
  assert.equal(parsePrice("۳۵۰٬۰۰۰ تومان"), 350000);
  assert.equal(parsePrice("350,000"), 350000);
  assert.equal(parsePrice("٣٥٠ ٠٠٠"), 350000);
  assert.equal(displayPrice(350000), "۳۵۰٬۰۰۰");
});

test("rejects decimals, malformed grouping, negative, zero and unsafe amounts", () => {
  for (const value of ["۱٫۵", "3.5", "-200", "0", "۳٬۵۰", "۱e۴", "", "9007199254740992"]) {
    assert.equal(parsePrice(value), null, value);
  }
  assert.equal(parsePrice("9007199254740991"), Number.MAX_SAFE_INTEGER);
});

test("variant edits survive filtering and stay pending until confirmed", () => {
  const saved = { "dawoodi-white": 350000, "dawoodi-yellow": 330000 };
  let drafts = editPrice({}, "dawoodi-white", "۳۶۰۰۰۰", 350000);
  drafts = editPrice(drafts, "dawoodi-yellow", "۳۴۰۰۰۰", 330000);
  assert.equal(catalog.filter((item) => searchKey(item.name).includes(searchKey("داوودي"))).length, 1);
  assert.deepEqual(Object.keys(drafts), ["dawoodi-white", "dawoodi-yellow"]);
  const preview = savePrices(saved, drafts);
  assert.deepEqual(preview, { "dawoodi-white": 360000, "dawoodi-yellow": 340000 });
  assert.equal(saved["dawoodi-white"], 350000);
  assert.equal(drafts["dawoodi-white"], "۳۶۰۰۰۰");
  assert.deepEqual(editPrice(drafts, "dawoodi-white", "350,000", 350000), { "dawoodi-yellow": "۳۴۰۰۰۰" });
  assert.equal(savePrices(saved, { ...drafts, "dawoodi-white": "-42" }), null);
});
