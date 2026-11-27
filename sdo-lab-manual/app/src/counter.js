// Visit counter: kept in memory, or in Redis when REDIS_URL is set (Practical 8).
export function memoryCounter() {
  let visits = 0;
  return { store: 'memory', incr: async () => ++visits };
}

export async function redisCounter(url) {
  const { createClient } = await import('redis');
  const redis = createClient({ url });
  redis.on('error', (err) => console.error('Redis error:', err.message));
  await redis.connect();
  return { store: 'redis', incr: () => redis.incr('visits') };
}
