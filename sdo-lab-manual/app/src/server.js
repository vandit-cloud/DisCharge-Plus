import { createApp } from './app.js';
import { memoryCounter, redisCounter } from './counter.js';

const port = process.env.PORT || 3000;
const version = process.env.APP_VERSION || '1.0.0';
const counter = process.env.REDIS_URL ? await redisCounter(process.env.REDIS_URL) : memoryCounter();

const server = createApp({ counter, version }).listen(port, () =>
  console.log(`ait-devops-demo v${version} listening on port ${port} (visits stored in ${counter.store})`));

// Stop cleanly when Docker or Kubernetes sends SIGTERM
process.on('SIGTERM', () => {
  console.log('SIGTERM received, shutting down');
  server.close(() => process.exit(0));
});
