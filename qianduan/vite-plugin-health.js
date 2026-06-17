/**
 * 简单的健康检查插件 - 添加 /health 等端点
 */

export default function healthCheckPlugin() {
  return {
    name: 'vite-plugin-health-check',

    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        if (req.url === '/health') {
          res.setHeader('Content-Type', 'application/json');
          res.setHeader('Access-Control-Allow-Origin', '*');
          res.statusCode = 200;
          res.end(JSON.stringify({
            status: 'pass',
            version: '1.0.0',
            service: 'ai-interview-frontend',
            timestamp: new Date().toISOString(),
            checks: { service: 'healthy', dependencies: 'ok' }
          }));
          return;
        }

        if (req.url === '/health/live') {
          res.setHeader('Content-Type', 'application/json');
          res.setHeader('Access-Control-Allow-Origin', '*');
          res.statusCode = 200;
          res.end(JSON.stringify({
            status: 'alive',
            timestamp: new Date().toISOString()
          }));
          return;
        }

        if (req.url === '/health/ready') {
          res.setHeader('Content-Type', 'application/json');
          res.setHeader('Access-Control-Allow-Origin', '*');
          res.statusCode = 200;
          res.end(JSON.stringify({
            status: 'ready',
            timestamp: new Date().toISOString(),
            components: { frontend: 'ready', static_files: 'ready' }
          }));
          return;
        }

        if (req.url === '/api/service-discovery') {
          res.setHeader('Content-Type', 'application/json');
          res.setHeader('Access-Control-Allow-Origin', '*');
          res.statusCode = 200;
          res.end(JSON.stringify({
            service: 'ai-interview-frontend',
            version: '1.0.0',
            consul: { enabled: true, healthCheck: '/health' },
            meta: { environment: 'development', region: 'local' }
          }));
          return;
        }

        next();
      });
    }
  };
}
