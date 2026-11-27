import express from 'express';
import os from 'node:os';
import client from 'prom-client';
import { memoryCounter } from './counter.js';

export function createApp({ counter = memoryCounter(), version = process.env.APP_VERSION || '1.0.0' } = {}) {
  const app = express();

  // Prometheus metrics (Practical 13)
  const registry = new client.Registry();
  client.collectDefaultMetrics({ register: registry });
  const requests = new client.Counter({
    name: 'http_requests_total',
    help: 'Total number of HTTP requests',
    labelNames: ['method', 'route', 'status'],
    registers: [registry],
  });
  const duration = new client.Histogram({
    name: 'http_request_duration_seconds',
    help: 'HTTP request duration in seconds',
    labelNames: ['route'],
    buckets: [0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1],
    registers: [registry],
  });

  app.use((req, res, next) => {
    const stop = duration.startTimer();
    res.on('finish', () => {
      const route = req.route?.path ?? 'unmatched';
      requests.inc({ method: req.method, route, status: res.statusCode });
      stop({ route });
    });
    next();
  });

  app.get('/', async (req, res) => {
    const visits = await counter.incr();
    const colour = version.startsWith('2') ? '#2e7d32' : '#1565c0';
    res.send(`<!doctype html>
<html><head><title>AIT DevOps Demo</title>
<style>body{font-family:Arial,sans-serif;margin:0;background:#f4f6f8}
header{background:${colour};color:#fff;padding:24px 32px}h1{margin:0}
main{padding:24px 32px}td{padding:6px 16px 6px 0}</style></head>
<body><header><h1>AIT DevOps Demo</h1><p>Version ${version}</p></header>
<main><table>
<tr><td><b>Served by (hostname)</b></td><td>${os.hostname()}</td></tr>
<tr><td><b>Visits</b></td><td>${visits} (stored in ${counter.store})</td></tr>
<tr><td><b>Health</b></td><td><a href="/api/health">/api/health</a></td></tr>
<tr><td><b>Metrics</b></td><td><a href="/metrics">/metrics</a></td></tr>
</table></main></body></html>`);
  });

  app.get('/api/health', (req, res) => res.json({ status: 'ok' }));

  app.get('/api/info', (req, res) =>
    res.json({ app: 'ait-devops-demo', version, hostname: os.hostname(), uptime: Math.round(process.uptime()) }));

  app.get('/api/visits', async (req, res) => res.json({ visits: await counter.incr(), store: counter.store }));

  app.get('/metrics', async (req, res) => {
    res.set('Content-Type', registry.contentType);
    res.send(await registry.metrics());
  });

  app.use((req, res) => res.status(404).json({ error: 'Not found' }));
  return app;
}
