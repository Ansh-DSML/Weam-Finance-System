"""
FILE: scripts/browser_probe.py
DOES: Drives a real headless Chrome through the DevTools protocol so QA can assert what a visitor's browser actually does.
HOLDS: Browser/Page helpers (goto, evaluate, click, press keys, set cookies, screenshot, set viewport, go offline and back), a Probe result with network requests,
      console errors, loaded fonts, LCP, CLS, horizontal overflow, and audits run inside the page: WCAG contrast of every text node, tap-target
      size, keyboard focus stops; used by the live QA tests (fonts, components, hero, mobile, accessibility). No extra installs: uses Chrome/Edge and the
      `websockets` package that uvicorn already brought in. One short-lived browser per run; it is killed afterwards.
"""
import asyncio
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import websockets

CANDIDATES = [os.environ.get("WEAM_CHROME", ""), r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]


def find_chrome() -> str | None:
    return next((c for c in CANDIDATES if c and Path(c).exists()), shutil.which("chrome") or shutil.which("msedge"))


OBSERVERS = """
(() => {
  window.__probe = {lcp: 0, cls: 0, longTasks: 0};
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) window.__probe.lcp = e.startTime; }).observe({type: 'largest-contentful-paint', buffered: true}); } catch (e) {}
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__probe.cls += e.value; }).observe({type: 'layout-shift', buffered: true}); } catch (e) {}
  try { new PerformanceObserver(l => { window.__probe.longTasks += l.getEntries().length; }).observe({type: 'longtask', buffered: true}); } catch (e) {}
})();
"""


# Contrast audit: for every visible element that owns text, compare its colour with the colour actually behind it. Elements over images or gradients are
# reported as "unknown" instead of guessed. Large text (24px, or 18.66px bold) needs 3:1, everything else 4.5:1 (WCAG 2.1 AA).
CONTRAST_JS = r"""
((rootSel, skipSel) => {
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; };
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const over = (top, bottom) => { const a = top.a + bottom.a * (1 - top.a); return a === 0 ? {r: 0, g: 0, b: 0, a: 0} : {r: (top.r * top.a + bottom.r * bottom.a * (1 - top.a)) / a, g: (top.g * top.a + bottom.g * bottom.a * (1 - top.a)) / a, b: (top.b * top.a + bottom.b * bottom.a * (1 - top.a)) / a, a}; };
  const ratio = (x, y) => { const a = lum(x), b = lum(y); return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); };
  const out = [], root = document.querySelector(rootSel) || document.body;
  const seen = new Set();
  for (const el of root.querySelectorAll('*')) {
    if (skipSel && el.closest(skipSel)) continue;
    if (!['A','BUTTON','P','H1','H2','H3','H4','LI','SPAN','B','SMALL','STRONG','EM','LABEL','SUMMARY','DT','DD','DIV','OUTPUT','INPUT','TEXTAREA','SELECT','OPTION','TD','TH','FIGCAPTION','I'].includes(el.tagName)) continue;
    const own = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()).map(n => n.textContent.trim()).join(' ');
    const isField = ['INPUT','TEXTAREA','SELECT'].includes(el.tagName);
    if (!own && !isField) continue;
    const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    if (cs.display === 'none' || cs.visibility === 'hidden' || r.width === 0 || r.height === 0 || el.closest('[hidden]')) continue;
    let alpha = 1, bg = {r: 255, g: 255, b: 255, a: 0}, unknown = false, n = el;
    const layers = [];
    while (n && n.nodeType === 1) {
      const s = getComputedStyle(n);
      alpha *= parseFloat(s.opacity);
      if (s.backgroundImage !== 'none') { unknown = true; break; }
      const c = parse(s.backgroundColor);
      if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; }
      n = n.parentElement;
    }
    if (unknown) { out.push({sel: el.tagName.toLowerCase() + '.' + (el.className || '').toString().split(' ')[0], text: (own || el.value || '').slice(0, 40), unknown: true}); continue; }
    let base = {r: 255, g: 255, b: 255, a: 1};
    for (let i = layers.length - 1; i >= 0; i--) base = over(layers[i], base);
    let fg = parse(cs.color); if (!fg) continue;
    fg = {...fg, a: fg.a * alpha};
    const eff = over(fg, base);
    const size = parseFloat(cs.fontSize), weight = parseInt(cs.fontWeight, 10) || 400;
    const large = size >= 24 || (size >= 18.66 && weight >= 700);
    const need = large ? 3 : 4.5, got = ratio(eff, base);
    const key = el.tagName + (el.className || '') + own.slice(0, 20) + got.toFixed(2);
    if (got + 0.005 < need && !seen.has(key)) { seen.add(key); out.push({sel: el.tagName.toLowerCase() + '.' + (el.className || '').toString().split(' ')[0], text: (own || el.value || '').slice(0, 40), ratio: Math.round(got * 100) / 100, need, size, weight}); }
  }
  return JSON.stringify(out);
})
"""

FOCUS_JS = r"""
(() => {
  const e = document.activeElement; if (!e || e === document.body) return JSON.stringify({none: true});
  const cs = getComputedStyle(e), r = e.getBoundingClientRect();
  const ring = (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2) || (cs.boxShadow !== 'none');
  return JSON.stringify({region: e.closest('footer') ? 'footer' : (e.closest('.consent') ? 'consent' : (e.closest('header') ? 'header' : 'main')), admin: !!e.closest('#wpadminbar'), band: (e.closest('[data-sg-band]') || {dataset: {}}).dataset.sgBand || '', tag: e.tagName.toLowerCase(), text: (e.textContent || e.getAttribute('aria-label') || e.name || '').trim().slice(0, 40), cls: (e.className || '').toString(),
    href: e.getAttribute('href') || '', ring, outline: cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor,
    inView: r.bottom > 0 && r.right > 0 && r.top < innerHeight && r.left < innerWidth, w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top + scrollY)});
})()
"""

TARGETS_JS = r"""
((rootSel) => {
  const root = document.querySelector(rootSel) || document.body, out = [];
  for (const e of root.querySelectorAll('a[href],button,summary,input:not([type=hidden]):not(.hp),select,textarea')) {
    const lab = (e.type === 'checkbox' || e.type === 'radio') ? e.closest('label') : null;      // a checkbox inside its label is tapped through the label
    const r = (lab || e).getBoundingClientRect(), cs = getComputedStyle(e);
    if (cs.display === 'none' || cs.visibility === 'hidden' || r.width === 0 || e.closest('[hidden]')) continue;
    const closed = e.closest('details:not([open])');
    if (closed && !(e.tagName === 'SUMMARY' && e.parentElement === closed)) continue;      // inside a collapsed details: nothing to tap until it is opened
    if (e.tagName === 'A' && getComputedStyle(e).display === 'inline') continue;   // inline text links are exempt (WCAG 2.5.8)
    out.push({sel: e.tagName.toLowerCase() + '.' + (e.className || '').toString().split(' ')[0], text: (e.textContent || e.name || '').trim().slice(0, 30), w: Math.round(r.width), h: Math.round(r.height)});
  }
  return JSON.stringify(out);
})
"""


class CDP:
    def __init__(self, ws):
        self.ws, self.n, self.pending, self.events = ws, 0, {}, []
        self.waiters: dict[str, list[asyncio.Future]] = defaultdict(list)
        self.task = asyncio.create_task(self._read())

    async def _read(self):
        try:
            async for raw in self.ws:
                msg = json.loads(raw)
                if "id" in msg:
                    fut = self.pending.pop(msg["id"], None)
                    if fut and not fut.done():
                        fut.set_result(msg)
                else:
                    self.events.append(msg)
                    for fut in self.waiters.pop(msg.get("method", ""), []):
                        if not fut.done():
                            fut.set_result(msg)
        except Exception:
            pass

    async def call(self, method: str, **params):
        self.n += 1
        fut = asyncio.get_running_loop().create_future()
        self.pending[self.n] = fut
        await self.ws.send(json.dumps({"id": self.n, "method": method, "params": params}))
        msg = await asyncio.wait_for(fut, 30)
        if "error" in msg:
            raise RuntimeError(f"{method}: {msg['error']}")
        return msg.get("result", {})

    def wait_event(self, method: str, timeout: float = 30):
        fut = asyncio.get_running_loop().create_future()
        self.waiters[method].append(fut)
        return asyncio.wait_for(fut, timeout)


@dataclass
class Probe:
    url: str
    width: int
    requests: list[dict] = field(default_factory=list)
    console_errors: list[str] = field(default_factory=list)
    fonts: list[dict] = field(default_factory=list)
    lcp_ms: float = 0.0
    cls: float = 0.0
    scroll_width: int = 0
    inner_width: int = 0
    title: str = ""

    @property
    def hosts(self) -> set[str]:
        from urllib.parse import urlparse
        return {urlparse(r["url"]).netloc for r in self.requests if r["url"].startswith("http")}

    @property
    def horizontal_overflow(self) -> bool:
        """True when the page is wider than the device. On a phone, Chrome silently widens the layout viewport (innerWidth) to fit wide content,
        so the requested device width, not innerWidth, is the reference."""
        return self.scroll_width > min(self.inner_width, self.width) + 1


class Page:
    def __init__(self, cdp: CDP, width: int, height: int, mobile: bool):
        self.cdp, self.width, self.height, self.mobile = cdp, width, height, mobile

    async def evaluate(self, expr: str):
        r = await self.cdp.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", "evaluate failed"))
        return r["result"].get("value")

    async def click(self, selector: str):
        await self.evaluate(f"document.querySelector({json.dumps(selector)}).click()")

    async def contrast_failures(self, root: str = "body", skip: str = "") -> list[dict]:
        """Text that fails WCAG AA against its real background, plus `unknown` entries where the background is an image or gradient."""
        return json.loads(await self.evaluate(f"({CONTRAST_JS})({json.dumps(root)}, {json.dumps(skip)})"))

    async def tap_targets(self, root: str = "body") -> list[dict]:
        return json.loads(await self.evaluate(f"({TARGETS_JS})({json.dumps(root)})"))

    async def press(self, key: str, shift: bool = False):
        code = {"Tab": 9, "Enter": 13, "Escape": 27, " ": 32, "ArrowRight": 39, "ArrowLeft": 37, "ArrowDown": 40, "ArrowUp": 38, "Home": 36, "End": 35}[key]
        for kind in ("rawKeyDown", "keyUp"):
            # Enter activates buttons and links on the keypress that only a full "keyDown" (with text) produces; rawKeyDown would just fire keydown/keyup.
            params = {"type": "keyDown" if (kind == "rawKeyDown" and key == "Enter") else kind, "key": key, "windowsVirtualKeyCode": code, "code": key if key != " " else "Space", "modifiers": 8 if shift else 0}
            if key == "Enter" and kind == "rawKeyDown":
                params["text"] = "\r"
            await self.cdp.call("Input.dispatchKeyEvent", **params)
        await asyncio.sleep(0.05)

    async def focused(self) -> dict:
        return json.loads(await self.evaluate(FOCUS_JS))

    async def tab_stops(self, limit: int = 120) -> list[dict]:
        """Press Tab until focus returns to the start; each entry describes the element that received focus."""
        stops: list[dict] = []
        await self.evaluate("document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0)")
        for _ in range(limit):
            await self.press("Tab")
            f = await self.focused()
            if f.get("none") or (stops and f["tag"] == stops[0]["tag"] and f["top"] == stops[0]["top"] and f["text"] == stops[0]["text"]):
                break
            stops.append(f)
        return stops

    async def hover(self, selector: str, nth: int = 0) -> dict:
        """Move the mouse over the nth match and return its computed colours, decoration and transform while hovered."""
        box = json.loads(await self.evaluate(f"""(() => {{ const e = document.querySelectorAll({json.dumps(selector)})[{nth}]; e.scrollIntoView({{block: 'center'}});
            const r = e.getBoundingClientRect(); return JSON.stringify({{x: r.left + r.width / 2, y: r.top + r.height / 2}}); }})()"""))
        await self.cdp.call("Input.dispatchMouseEvent", type="mouseMoved", x=box["x"], y=box["y"])
        await asyncio.sleep(0.4)                                  # longer than the 150ms transitions
        return json.loads(await self.evaluate(f"""(() => {{ const e = document.querySelectorAll({json.dumps(selector)})[{nth}], s = getComputedStyle(e);
            return JSON.stringify({{color: s.color, bg: s.backgroundColor, deco: s.textDecorationLine, transform: s.transform, shadow: s.boxShadow, hovered: e.matches(':hover')}}); }})()"""))

    async def resting(self, selector: str, nth: int = 0) -> dict:
        await self.cdp.call("Input.dispatchMouseEvent", type="mouseMoved", x=1, y=1)
        await asyncio.sleep(0.4)
        return json.loads(await self.evaluate(f"""(() => {{ const e = document.querySelectorAll({json.dumps(selector)})[{nth}], s = getComputedStyle(e);
            return JSON.stringify({{color: s.color, bg: s.backgroundColor, deco: s.textDecorationLine, transform: s.transform, shadow: s.boxShadow}}); }})()"""))

    async def offline(self, on: bool = True):
        """Take this page's network away (or give it back): every request fails the way it does on a dropped connection (fetch rejects with a TypeError)."""
        await self.cdp.call("Network.enable")
        await self.cdp.call("Network.emulateNetworkConditions", offline=on, latency=0, downloadThroughput=-1, uploadThroughput=-1)

    async def reduced_motion(self, on: bool = True):
        await self.cdp.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce" if on else "no-preference"}])

    async def fill(self, selector: str, value: str):
        await self.evaluate(f"""(() => {{ const e = document.querySelector({json.dumps(selector)}); if (e.type === 'checkbox') {{ e.checked = {json.dumps(value == 'on')}; }}
            else {{ e.value = {json.dumps(value)}; }} e.dispatchEvent(new Event('input', {{bubbles: true}})); e.dispatchEvent(new Event('change', {{bubbles: true}})); }})()""")

    async def wait_for(self, expression: str, timeout_ms: int = 8000) -> bool:
        end = time.time() + timeout_ms / 1000
        while time.time() < end:
            if await self.evaluate(f"Boolean({expression})"):
                return True
            await asyncio.sleep(0.1)
        return False

    async def set_cookies(self, cookies: dict[str, str], url: str):
        for name, value in cookies.items():
            await self.cdp.call("Network.setCookie", name=name, value=value, url=url, httpOnly=True)

    async def wait(self, ms: int):
        await asyncio.sleep(ms / 1000)

    async def screenshot(self, path: str | Path, full_page: bool = False):
        import base64
        r = await self.cdp.call("Page.captureScreenshot", format="png", captureBeyondViewport=full_page)
        Path(path).write_bytes(base64.b64decode(r["data"]))

    async def set_viewport(self, width: int, height: int, mobile: bool = False):
        self.width, self.height, self.mobile = width, height, mobile
        await self.cdp.call("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=mobile)

    async def goto(self, url: str, settle_ms: int = 2500) -> Probe:
        self.cdp.events.clear()
        loaded = self.cdp.wait_event("Page.loadEventFired")
        await self.cdp.call("Page.navigate", url=url)
        await loaded
        await self.wait(settle_ms)
        return await self.snapshot(url)

    async def snapshot(self, url: str = "") -> Probe:
        p = Probe(url=url or await self.evaluate("location.href"), width=self.width)
        for ev in self.cdp.events:
            m, a = ev.get("method"), ev.get("params", {})
            if m == "Network.responseReceived":
                p.requests.append({"url": a["response"]["url"], "status": a["response"]["status"], "type": a.get("type"),
                                   "mime": a["response"].get("mimeType"), "id": a["requestId"]})
            elif m == "Network.loadingFailed":
                p.requests.append({"url": a.get("url", ""), "status": 0, "type": a.get("type"), "error": a.get("errorText"), "id": a["requestId"]})
            elif m == "Runtime.exceptionThrown":
                p.console_errors.append(a["exceptionDetails"].get("text", "") + " " + str(a["exceptionDetails"].get("exception", {}).get("description", "")))
            elif m == "Runtime.consoleAPICalled" and a.get("type") in ("error", "assert"):
                p.console_errors.append(" ".join(str(x.get("value", x.get("description", ""))) for x in a.get("args", [])))
            elif m == "Log.entryAdded" and a["entry"].get("level") == "error":
                p.console_errors.append(a["entry"].get("text", "") + " " + a["entry"].get("url", ""))
        info = await self.evaluate("""JSON.stringify({sw: document.documentElement.scrollWidth, iw: window.innerWidth, title: document.title,
            fonts: [...document.fonts].map(f => ({family: f.family.replace(/['"]/g, ''), weight: f.weight, status: f.status})),
            probe: window.__probe || {}})""")
        d = json.loads(info)
        p.scroll_width, p.inner_width, p.title, p.fonts = d["sw"], d["iw"], d["title"], d["fonts"]
        p.lcp_ms, p.cls = d["probe"].get("lcp", 0), d["probe"].get("cls", 0)
        return p


class Browser:
    def __init__(self, chrome: str | None = None):
        self.chrome = chrome or find_chrome()
        if not self.chrome:
            raise RuntimeError("Chrome/Edge not found (set WEAM_CHROME)")
        self.proc: subprocess.Popen | None = None
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.pages: list = []

    async def __aenter__(self) -> "Browser":
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.proc = subprocess.Popen([self.chrome, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", "--mute-audio",
                                      f"--remote-debugging-port={self.port}", "--remote-allow-origins=*", f"--user-data-dir={self.tmp.name}",
                                      "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        end = time.time() + 20
        while time.time() < end:
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/version", timeout=1).read()
                return self
            except Exception:
                await asyncio.sleep(0.3)
        raise RuntimeError("Chrome did not start")

    async def new_page(self, width: int = 1440, height: int = 900, mobile: bool = False, consent: str | None = "granted") -> Page:
        """`consent` is the visitor's usage-counts choice set before any page script runs: "granted" (the default, so existing journeys behave as before), "denied", or None for a first-time visitor who sees the banner."""
        targets = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json", timeout=5).read())
        ws_url = next(t["webSocketDebuggerUrl"] for t in targets if t["type"] == "page")
        ws = await websockets.connect(ws_url, max_size=64 * 1024 * 1024)
        cdp = CDP(ws)
        self.pages.append((cdp, ws))
        for domain in ("Network", "Page", "Runtime", "Log"):
            await cdp.call(f"{domain}.enable")
        await cdp.call("Page.addScriptToEvaluateOnNewDocument", source=OBSERVERS)
        if consent:
            await cdp.call("Page.addScriptToEvaluateOnNewDocument", source=f"if (!/(^|;\\s*)weam_consent=/.test(document.cookie)) document.cookie = 'weam_consent={consent}; path=/; max-age=86400';")
        await cdp.call("Network.setCacheDisabled", cacheDisabled=True)
        page = Page(cdp, width, height, mobile)
        await page.set_viewport(width, height, mobile)
        return page

    async def __aexit__(self, *exc):
        for cdp, ws in self.pages:
            cdp.task.cancel()
            await ws.close()
        if self.proc:
            subprocess.run(["taskkill", "/PID", str(self.proc.pid), "/T", "/F"], capture_output=True)
        self.tmp.cleanup()


async def probe_url(url: str, width: int = 1440, height: int = 900, mobile: bool = False, settle_ms: int = 2500) -> Probe:
    async with Browser() as b:
        page = await b.new_page(width, height, mobile)
        return await page.goto(url, settle_ms)


def main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--mobile", action="store_true")
    a = ap.parse_args(argv)
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    p = asyncio.run(probe_url(a.url, a.width, a.height, a.mobile))
    print(json.dumps({"title": p.title, "hosts": sorted(p.hosts), "requests": len(p.requests), "console_errors": p.console_errors,
                      "fonts": p.fonts, "lcp_ms": round(p.lcp_ms), "cls": round(p.cls, 4), "overflow": p.horizontal_overflow}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
