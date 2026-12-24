// tiny static server for dist: node serve.mjs [port]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), 'dist'), port = +(process.argv[2] || 4862)
const T = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', avif: 'image/avif', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', svg: 'image/svg+xml', woff2: 'font/woff2', bin: 'application/octet-stream', json: 'application/json' }
http.createServer((q, r) => {
  let p; try { p = path.normalize(path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname))) } catch { r.writeHead(400).end(); return }
  if (p !== root && !p.startsWith(root + path.sep)) { r.writeHead(403).end(); return }
  if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, 'index.html')
  fs.stat(p, (e, s) => { if (e) { r.writeHead(404).end('not found'); return } r.writeHead(200, { 'content-type': T[path.extname(p).slice(1)] || 'application/octet-stream', 'content-length': s.size, 'cache-control': p.includes(path.sep + 'assets' + path.sep) ? 'max-age=31536000' : 'no-cache' }); fs.createReadStream(p).pipe(r) })
}).listen(port, '127.0.0.1', () => console.log('http://127.0.0.1:' + port))
