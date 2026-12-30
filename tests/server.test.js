"use strict";

const assert = require("node:assert/strict");
const { test } = require("node:test");
const { createServer } = require("../src/server");

async function request(server, path) {
  const { port } = server.address();
  const res = await fetch(`http://127.0.0.1:${port}${path}`);
  return { status: res.status, body: await res.json() };
}

test("serves /, /healthz, /ready, and returns 404 for unknown paths", async () => {
  const server = createServer();
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  try {
    const root = await request(server, "/");
    assert.equal(root.status, 200);
    assert.equal(root.body.service, "cloud-platform");

    const health = await request(server, "/healthz");
    assert.equal(health.status, 200);
    assert.equal(health.body.status, "ok");

    const ready = await request(server, "/ready");
    assert.equal(ready.status, 200);
    assert.equal(ready.body.status, "ready");

    const missing = await request(server, "/unknown");
    assert.equal(missing.status, 404);
  } finally {
    await new Promise((resolve) => server.close(resolve));
  }
});
