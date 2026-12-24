// Redraw the site's pictures (web/img) from the CAD. Run after the model changes, then commit the images:
//   npm run build && npm run pictures            all pictures
//   npm run pictures -- toolhead stage-toolhead  only some of them ("parts" = every printed-part thumbnail)
// Needs Playwright with Chromium. PLAYWRIGHT=<module> and CHROMIUM=<executable> override what is used.
const http = require('http'), fs = require('fs'), path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const VIEWER = path.join(__dirname, '..', '..'), ROOT = path.join(VIEWER, '..'), OUT = path.join(VIEWER, 'web', 'img');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const bundle = require('esbuild').buildSync({ entryPoints: [path.join(__dirname, 'scene.js')], bundle: true, format: 'esm', target: 'es2022', write: false }).outputFiles[0].text;
const parts = JSON.parse(execFileSync('python3', [path.join(VIEWER, 'web', 'build_site.py'), '--printed-files'], { encoding: 'utf8' }));

const server = http.createServer((req, res) => {
  const url = decodeURIComponent(req.url.split('?')[0]);
  if (url === '/') { res.writeHead(200, { 'Content-Type': 'text/html' }); return res.end('<!doctype html><script type="module" src="/scene.js"></script>'); }
  if (url === '/scene.js') { res.writeHead(200, { 'Content-Type': 'text/javascript' }); return res.end(bundle); }
  const f = path.join(ROOT, url);
  if (!f.startsWith(ROOT) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
const jobs = [['hero'], ['stage-frame', 'stage', 'frame'], ['stage-z', 'stage', 'z'], ['stage-gantry', 'stage', 'gantry'],
  ['stage-toolhead', 'stage', 'toolhead'], ['stage-belts', 'stage', 'belts'], ['toolhead'], ['belts'],
  ...parts.map(f => ['parts/' + path.basename(f, '.stl'), 'part', f])];
const want = process.argv.slice(2);
const todo = jobs.filter(([n]) => !want.length || want.includes(n) || (want.includes('parts') && n.startsWith('parts/')));

server.listen(0, async () => {
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  let failed = false;
  const worker = async () => {
    const page = await browser.newPage();
    page.on('pageerror', e => { failed = true; console.error(e.message); });
    await page.goto(`http://127.0.0.1:${server.address().port}/`);
    await page.waitForFunction(() => window.ready); await page.evaluate(() => window.ready);
    for (let job; (job = todo.shift());) {
      const [name, fn = name, arg] = job, t = Date.now();
      const url = await page.evaluate(([f, a]) => window.shots[f](a), [fn, arg]);
      const buf = Buffer.from(url.split(',')[1], 'base64');
      const file = path.join(OUT, name + '.webp');
      fs.mkdirSync(path.dirname(file), { recursive: true }); fs.writeFileSync(file, buf);
      console.log(`${name}.webp ${(buf.length / 1024).toFixed(0)} kB ${((Date.now() - t) / 1000).toFixed(1)} s`);
    }
  };
  await Promise.all(Array.from({ length: Number(process.env.JOBS || 2) }, worker));
  await browser.close(); server.close(); process.exit(failed ? 1 : 0);
});
