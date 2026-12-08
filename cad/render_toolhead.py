"""Product-style renders of the Rev 20.4 toolhead, taken from the three.js viewer (real z-buffer and creased normals)
with Playwright: front, rear, exploded, underside. Writes docs/img/toolhead_rev19_render.png.

Needs Playwright/Chromium (Node or Python `playwright`). Build the viewer first: (cd viewer && npm run build)."""
import functools, http.server, os, shutil, socketserver, subprocess, tempfile, threading
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWS = [("iso", "Front: 4010 on the hotend mount, M12 probe on the left"),
         ("rear", "Rear: E34M1 Rear Inlet with the 5015"),
         ("exploded", "Exploded: own parts out of the E34M1 parts; hotend drops out below"),
         ("under", "Underside: Dual Horns round the Volcano nozzle")]


def crop(im, pad=40):
    a = np.asarray(im.convert("RGB")).astype(int)
    bg = a[a.shape[0] - 60, a.shape[1] // 2]                    # stage background (inside the rounded border)
    mask = np.abs(a - bg).sum(axis=2) > 18
    mask[:90, :260] = False                                     # stage label ("Toolhead")
    mask[:16], mask[-16:], mask[:, :16], mask[:, -16:] = False, False, False, False   # stage border
    ys, xs = np.where(mask)
    return im.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width), min(ys.max() + pad, im.height)))


def _capture_python(out_dir):
    from playwright.sync_api import sync_playwright

    site_dir = os.path.join(ROOT, "viewer", "site")

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

    handler = functools.partial(QuietHandler, directory=site_dir)
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            url = f"http://127.0.0.1:{port}/#tool"
            launch_kw = {"args": ["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl"]}
            for exe in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
                if os.path.exists(exe):
                    launch_kw["executable_path"] = exe
                    break
            with sync_playwright() as pw:
                browser = pw.chromium.launch(**launch_kw)
                page = browser.new_page(viewport={"width": 1100, "height": 900}, device_scale_factor=2)
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                canvas = page.locator("#cad-viewer canvas")
                specs = [
                    ("iso", "iso", 0, 125, None),
                    ("rear", "reverse", 0, 125, None),
                    ("exploded", "iso", 100, 105, None),
                    ("under", "iso", 0, 125, (40, -150)),
                ]
                for name, cam, exp, zoom, drag in specs:
                    page.goto("about:blank")
                    page.goto(url)
                    page.wait_for_selector("#cad-viewer .hc-status[hidden]", state="attached", timeout=15000)
                    page.wait_for_timeout(800)
                    page.evaluate(
                        """([cam, e, z]) => {
                            const set = (k, v, ev) => { const el = document.querySelector(`[data-control=${k}]`); el.value = v; el.dispatchEvent(new Event(ev)); };
                            set('camera', cam, 'change'); set('explode', e, 'input'); set('zoom', z, 'input');
                        }""",
                        [cam, exp, zoom],
                    )
                    if drag:
                        b = canvas.bounding_box()
                        x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
                        page.mouse.move(x, y)
                        page.mouse.down()
                        page.mouse.move(x + drag[0], y + drag[1], steps=12)
                        page.mouse.up()
                    page.wait_for_timeout(600)
                    canvas.screenshot(path=os.path.join(out_dir, f"{name}.png"))
                browser.close()
                if errors:
                    raise RuntimeError(f"page errors: {errors}")
        finally:
            httpd.shutdown()


with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ)
    if "NODE_PATH" not in env and shutil.which("npm"):
        env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    try:
        subprocess.run(["node", os.path.join(ROOT, "viewer", "render_toolhead.cjs"), tmp], check=True, env=env)
    except (subprocess.CalledProcessError, FileNotFoundError):
        _capture_python(tmp)
    shots = [crop(Image.open(os.path.join(tmp, f"{k}.png"))) for k, _ in VIEWS]

fig, axs = plt.subplots(2, 2, figsize=(14, 11), facecolor="white")
for ax, im, (_, title) in zip(axs.flat, shots, VIEWS):
    ax.imshow(im); ax.set_title(title, fontsize=12, fontweight="bold"); ax.axis("off")
fig.suptitle("Toolhead Rev 20.4: E34M1, Egypt remix (purple / green) + own CR-10 hotend mount and Bowden cap (blue), M12 mount (orange)",
             fontsize=13, fontweight="bold")
fig.tight_layout()
out = os.path.join(ROOT, "docs", "img", "toolhead_rev19_render.png")
fig.savefig(out, dpi=110, facecolor="white"); print(out)
