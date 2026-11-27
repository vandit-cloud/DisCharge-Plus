# AIT DevOps Demo

A small Node.js + Express app used in the DevOps lab practicals.

| Endpoint | Purpose |
|---|---|
| `/` | Home page: version, hostname and visit count |
| `/api/health` | Health check |
| `/api/info` | App name, version, hostname, uptime |
| `/api/visits` | Visit counter (memory, or Redis when `REDIS_URL` is set) |
| `/metrics` | Prometheus metrics |

```bash
npm install
npm test
npm start          # http://localhost:3000
```
