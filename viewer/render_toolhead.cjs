// Screenshots of the toolhead scene in the built viewer (viewer/site), for cad/render_toolhead.py.
// Usage: node viewer/render_toolhead.cjs <outdir>   (needs Playwright + Chromium; run `npm run build` first)
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const SITE = path.join(__dirname, 'site'), OUT = process.argv[2];
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json' };
const server = http.createServer((req, res) => {
  const f = path.join(SITE, decodeURIComponent(req.url.split(/[?#]/)[0]).replace(/\/$/, '/index.html'));
  if (!f.startsWith(SITE) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
server.listen(0, async () => {
  const url = `http://127.0.0.1:${server.address().port}/viewer/#tool`;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 2 });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  const canvas = page.locator('[data-viewer] canvas');
  async function view(name, { camera = 'iso', explode = 0, drag = null, zoom = 125 }) {
    await page.goto('about:blank'); await page.goto(url); await page.waitForTimeout(2500);
    await page.evaluate(([cam, e, z]) => {
      const set = (k, v, ev) => { const el = document.querySelector(`[data-control=${k}]`); el.value = v; el.dispatchEvent(new Event(ev)); };
      set('camera', cam, 'change'); set('explode', e, 'input'); set('zoom', z, 'input');
    }, [camera, explode, zoom]);
    if (drag) {
      const b = await canvas.boundingBox(), x = b.x + b.width / 2, y = b.y + b.height / 2;
      await page.mouse.move(x, y); await page.mouse.down();
      await page.mouse.move(x + drag[0], y + drag[1], { steps: 12 }); await page.mouse.up();
    }
    await page.waitForTimeout(600);
    await canvas.screenshot({ path: path.join(OUT, name + '.png') });
  }
  await view('iso', {});
  await view('rear', { camera: 'reverse' });
  await view('exploded', { explode: 100, zoom: 105 });
  await view('under', { drag: [40, -150] });
  await browser.close(); server.close();
  if (errors.length) { console.error('page errors:', errors); process.exit(1); }
  console.log('ok');
});
