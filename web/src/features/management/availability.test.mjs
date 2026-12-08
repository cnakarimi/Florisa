import assert from "node:assert/strict";
import test from "node:test";

import { isManagementEnabled } from "./availability.ts";

test("the management prototype is available in local development", () => {
  assert.equal(isManagementEnabled({ NODE_ENV: "development" }), true);
  assert.equal(isManagementEnabled({
    NODE_ENV: "development",
    VERCEL_ENV: "development",
  }), true);
});

test("a recognized preview must opt in explicitly", () => {
  assert.equal(isManagementEnabled({ VERCEL_ENV: "preview" }), false);
  assert.equal(isManagementEnabled({
    NODE_ENV: "development",
    VERCEL_ENV: "preview",
    MANAGEMENT_PREVIEW_ENABLED: "true",
  }), false);
  assert.equal(isManagementEnabled({
    NODE_ENV: "production",
    VERCEL_ENV: "preview",
    MANAGEMENT_PREVIEW_ENABLED: "1",
  }), true);
});

test("production and unidentified deployments return false even with the flag", () => {
  assert.equal(isManagementEnabled({}), false);
  for (const deployment of [undefined, "production", "other"]) {
    assert.equal(isManagementEnabled({
      NODE_ENV: "production",
      VERCEL_ENV: deployment,
      MANAGEMENT_PREVIEW_ENABLED: "1",
    }), false);
  }

  assert.equal(isManagementEnabled({
    NODE_ENV: "development",
    VERCEL_ENV: "production",
    MANAGEMENT_PREVIEW_ENABLED: "1",
  }), false);
});
