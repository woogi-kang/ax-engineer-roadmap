// A small stand-in for VS Code Live Preview's server, used only to take the deck's browser shots.
// It serves one folder at http://127.0.0.1:3000/ like Live Preview does, and answers a missing file with
// the same "File not found" page that Live Preview 0.4.20 writes (src/server/serverUtils/contentLoader.ts,
// createPageDoesNotExist), so the 404 slide shows that page's real words.
// Usage: node tools/lpserver.js <folder> [port]
const http = require('http');
const fs = require('fs');
const path = require('path');
const root = fs.realpathSync(process.argv[2]);
const port = +(process.argv[3] || 3000);
const TYPES = { '.html': 'text/html; charset=UTF-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.css': 'text/css' };
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
// The shot script changes the folder contents between requests. Match real directory
// entries at request time and never follow links or pass URL segments to readFile.
function findFile(rel) {
  const parts = rel.split('/').filter(Boolean);
  let dir = root;
  for (const [i, segment] of parts.entries()) {
    const entry = fs.readdirSync(dir, { withFileTypes: true }).find(item => item.name === segment);
    if (!entry || entry.isSymbolicLink()) return null;
    if (i === parts.length - 1) return entry.isFile() ? path.join(dir, entry.name) : null;
    if (!entry.isDirectory()) return null;
    dir = path.join(dir, entry.name);
  }
  return null;
}

http.createServer((req, res) => {
  let rel;
  try {
    rel = decodeURIComponent(req.url.split('?')[0].split('#')[0]);
  } catch {
    res.writeHead(400);
    return res.end();
  }
  if (rel.endsWith('/')) rel += 'index.html';
  function reply(err, data) {
    if (err) {
      const body = `
		<!DOCTYPE html>
		<html>
			<head>
				<title>File not found</title>
			</head>
			<body>
				<h1>File not found</h1>
				<p>The file <b>"${esc(path.join(root, rel))}"</b> cannot be found. It may have been moved, edited, or deleted.</p>
			</body>
		</html>
		`;
      res.writeHead(404, { 'Content-Type': 'text/html; charset=UTF-8' });
      return res.end(body);
    }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(rel)] || 'application/octet-stream' });
    res.end(data);
  }
  let file;
  try { file = findFile(rel); } catch { return reply(true); }
  if (!file) return reply(true);
  fs.readFile(file, reply);
}).listen(port, '127.0.0.1', () => console.log(`serving ${root} at http://127.0.0.1:${port}/`));
