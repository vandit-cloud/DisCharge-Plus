import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { createApp } from '../src/app.js';

let server;
let base;

before(() => new Promise((resolve) => {
  server = createApp({ version: '1.0.0' }).listen(0, () => {
    base = `http://localhost:${server.address().port}`;
    resolve();
  });
}));

after(() => server.close());

test('GET /api/health returns ok', async () => {
  const res = await fetch(`${base}/api/health`);
  assert.equal(res.status, 200);
  assert.deepEqual(await res.json(), { status: 'ok' });
});

test('GET /api/info returns the app name and version', async () => {
  const body = await (await fetch(`${base}/api/info`)).json();
  assert.equal(body.app, 'ait-devops-demo');
  assert.equal(body.version, '1.0.0');
});

test('GET /api/visits counts every visit', async () => {
  const first = await (await fetch(`${base}/api/visits`)).json();
  const second = await (await fetch(`${base}/api/visits`)).json();
  assert.equal(second.visits, first.visits + 1);
});

test('GET /metrics exposes Prometheus metrics', async () => {
  const text = await (await fetch(`${base}/metrics`)).text();
  assert.match(text, /http_requests_total/);
  assert.match(text, /process_cpu_seconds_total/);
});

test('unknown route returns 404', async () => {
  const res = await fetch(`${base}/no-such-page`);
  assert.equal(res.status, 404);
});
