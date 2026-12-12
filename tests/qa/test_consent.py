"""
FILE: tests/qa/test_consent.py
DOES: QA for Task 10.4: nothing is counted, stored or sent until the visitor accepts, in every region, and the choice banner is usable by everyone.
HOLDS: Static checks on the scripts (storage and sending only behind the consent answer, Google Analytics only behind a valid id and "granted"), and live Chrome journeys:
      a first-time visitor sees equal Accept and Decline buttons and nothing is sent or stored; Accept starts the counts; Decline keeps them off and clears keys; the footer link reopens the
      choice and withdrawing stops everything; Global Privacy Control means "no" without a banner; the same behaviour in four regions (browser language, time zone and header); keyboard use;
      320 px layout; the optional Google Analytics id loads only after Accept and stops on withdrawal.
"""
import asyncio
import json
import os
import re

import pytest
from qa_helpers import ROOT, load_script, read, wp_cli

probe = load_script("browser_probe")
THEME = ROOT / "wordpress/wp-content/themes/weam"
BASE = os.getenv("GATEWAY_URL")
live_browser = pytest.mark.skipif(not BASE or not probe.find_chrome(), reason="needs GATEWAY_URL and Chrome")
CONSENT_JS, TRACKING_JS, ANALYTICS_JS = (read(THEME / f"assets/js/{n}.js") for n in ("consent", "tracking", "analytics"))


# ---------------------------------------------------------------- static

def test_only_the_tracking_and_consent_scripts_touch_storage_and_cookies():
    for f in sorted((THEME / "assets/js").glob("*.js")):
        src = read(f)
        writes = re.findall(r"(sessionStorage\.setItem|localStorage|document\.cookie\s*=|indexedDB)", src)
        if f.name in ("tracking.js", "consent.js"):
            continue
        assert not writes, f"{f.name} stores something: {writes}"
    assert "localStorage" not in TRACKING_JS + CONSENT_JS, "no long-lived storage: the session keys die with the tab"
    assert re.findall(r"document\.cookie\s*=", CONSENT_JS) and len(re.findall(r"document\.cookie\s*=", CONSENT_JS)) == 1
    assert "document.cookie" not in TRACKING_JS


def test_tracking_stores_and_sends_only_when_the_answer_is_granted():
    assert "function allowed() { return !!consent && consent.state() === 'granted'; }" in TRACKING_JS, "a missing consent script must mean no tracking"
    send = TRACKING_JS[TRACKING_JS.index("function send("):TRACKING_JS.index("function rememberCampaign")]
    assert send.index("if (!allowed()) return;") < send.index("session()") < send.index("sendBeacon")
    assert "sessionStorage.setItem" not in TRACKING_JS.split("function session()")[0], "nothing is stored while the script is only loading"
    for needle in ("rememberCampaign()", "watchHero()"):
        body = TRACKING_JS[TRACKING_JS.index("function start()"):]
        assert needle in body
    assert "if (allowed()) start();" in TRACKING_JS
    assert "consent.onChange" in TRACKING_JS


def test_declining_clears_the_keys_the_scripts_wrote():
    for key in ("weam_sid", "weam_utm", "weam_cta"):
        assert key in CONSENT_JS and key in TRACKING_JS + read(THEME / "assets/js/forms.js"), key


def test_google_analytics_needs_a_valid_id_and_a_granted_choice():
    assert "/^G-[A-Z0-9]{6,14}$/" in ANALYTICS_JS and "analytics_storage: 'granted'" in ANALYTICS_JS and "ad_storage: 'denied'" in ANALYTICS_JS
    assert "anonymize_ip: true" in ANALYTICS_JS and "allow_google_signals: false" in ANALYTICS_JS
    assert "if (consent.state() === 'granted') load();" in ANALYTICS_JS and "if (!consent ||" in ANALYTICS_JS
    assert ANALYTICS_JS.count("createElement('script')") == 1 and ANALYTICS_JS.count("https://www.googletagmanager.com/gtag/js") == 1


def test_the_banner_is_markup_not_script_and_hidden_without_javascript():
    footer = read(THEME / "footer.php")
    assert re.search(r'<section class="consent" data-weam-consent role="region" aria-labelledby="consent-h" hidden>', footer)
    assert footer.count("data-consent-accept") == 1 and footer.count("data-consent-decline") == 1
    assert "Privacy choices</button>" in footer and "aria-live=\"polite\" data-consent-status" in footer


def test_scripts_load_in_the_right_order():
    enq = read(THEME / "inc/enqueue.php")
    assert "wp_enqueue_script('weam-consent'" in enq
    assert "['weam-consent'], weam_asset_ver('js/tracking.js')" in enq
    assert "['weam-consent', 'weam-tracking'], weam_asset_ver('js/analytics.js')" in enq
    assert "'gaId'" in enq


# ---------------------------------------------------------------- live browser helpers

def run(coro):
    return asyncio.run(coro)


SPY = """(() => { window.__beacons = []; const real = navigator.sendBeacon ? navigator.sendBeacon.bind(navigator) : null;
  navigator.sendBeacon = (url, data) => { window.__beacons.push(String(url)); return true; };
  const f = window.fetch.bind(window); window.fetch = (u, o) => { if (String(u).includes('/leads/events')) { window.__beacons.push(String(u)); return Promise.resolve(new Response(null, {status: 204})); } return f(u, o); };
  document.addEventListener('click', e => { if (e.target.closest('[data-cta]')) e.preventDefault(); }, true); })()"""

STATE = """JSON.stringify({beacons: window.__beacons || [], keys: ['weam_sid','weam_utm','weam_cta'].filter(k => sessionStorage.getItem(k) !== null), cookie: (document.cookie.match(/weam_consent=(\\w+)/) || [])[1] || '',
  banner: (() => { const b = document.querySelector('[data-weam-consent]'); return !!b && !b.hidden; })(), active: document.activeElement.tagName + ':' + (document.activeElement.textContent || '').trim().slice(0, 20)})"""


async def visit(b, path="/about/", consent=None, width=1280, mobile=False, before=None):
    p = await b.new_page(width, 900, mobile=mobile, consent=consent)
    if before:
        await p.cdp.call("Page.addScriptToEvaluateOnNewDocument", source=before)
    await p.goto(f"{BASE}{path}?nocache=1", settle_ms=500)
    await p.evaluate(SPY)
    return p


async def state(p):
    return json.loads(await p.evaluate(STATE))


async def click_cta(p):
    await p.evaluate("document.querySelector('main [data-cta], [data-cta]').click()")
    await p.wait(300)


# ---------------------------------------------------------------- live browser

@live_browser
def test_a_first_time_visitor_sees_an_equal_choice_and_nothing_is_stored_or_sent():
    async def go():
        async with probe.Browser() as b:
            p = await visit(b)
            before = await state(p)
            await click_cta(p)
            await p.evaluate("window.weamTrack('hero_view')")
            after = await state(p)
            geo = await p.evaluate("""JSON.stringify([...document.querySelectorAll('[data-consent-accept],[data-consent-decline]')].map(e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return {t: e.textContent.trim(), w: Math.round(r.width), h: Math.round(r.height), bg: s.backgroundColor, fg: s.color, border: s.borderColor, weight: s.fontWeight}; }))""")
            semantics = await p.evaluate("(() => { const b = document.querySelector('[data-weam-consent]'); return {role: b.getAttribute('role'), label: document.getElementById(b.getAttribute('aria-labelledby')).textContent, link: !!b.querySelector('a[href*=\"/privacy/\"]')}; })()")
            return before, after, json.loads(geo), semantics
    before, after, geo, semantics = run(go())
    assert before["banner"] and before["cookie"] == "" and before["active"].startswith("BODY"), "banner shown, no cookie, and focus is not taken from the page"
    assert after["beacons"] == [] and after["keys"] == [], "before a choice nothing is sent and nothing is stored, even when a button is pressed"
    accept, decline = geo
    assert accept["t"] == "Accept counts" and decline["t"] == "Decline"
    assert (accept["w"], accept["h"], accept["bg"], accept["fg"], accept["border"], accept["weight"]) == (decline["w"], decline["h"], decline["bg"], decline["fg"], decline["border"], decline["weight"]), "Decline must be exactly as easy to see and press as Accept"
    assert accept["h"] >= 44 and accept["w"] >= 44
    assert semantics == {"role": "region", "label": "Your privacy choices", "link": True}


@live_browser
def test_accept_starts_the_counts_and_is_remembered():
    async def go():
        async with probe.Browser() as b:
            p = await visit(b)
            await p.click("[data-consent-accept]")
            await p.wait(200)
            granted = await state(p)
            status = await p.evaluate("document.querySelector('[data-consent-status]').textContent")
            await click_cta(p)
            counted = await state(p)
            await p.goto(f"{BASE}/about/?nocache=1", settle_ms=500)         # a new page view: the choice is remembered, the banner stays away
            again = await state(p)
            return granted, status, counted, again
    granted, status, counted, again = run(go())
    assert granted["cookie"] == "granted" and not granted["banner"] and status == "Usage counts are on."
    assert counted["beacons"] and all(u.endswith("/leads/events") for u in counted["beacons"]) and "weam_sid" in counted["keys"]
    assert again["cookie"] == "granted" and not again["banner"]


@live_browser
def test_decline_keeps_everything_off_and_is_remembered():
    async def go():
        async with probe.Browser() as b:
            p = await visit(b)
            await p.click("[data-consent-decline]")
            await p.wait(200)
            declined = await state(p)
            await click_cta(p)
            await p.evaluate("window.weamTrack('anything')")
            counted = await state(p)
            await p.goto(f"{BASE}/about/?nocache=1&utm_source=mail", settle_ms=500)
            again = await state(p)
            return declined, counted, again, await p.evaluate("document.querySelector('[data-consent-status]').textContent")
    declined, counted, again, status = run(go())
    assert declined["cookie"] == "denied" and not declined["banner"]
    assert counted["beacons"] == [] and counted["keys"] == []
    assert again["cookie"] == "denied" and not again["banner"] and again["keys"] == [], "campaign tags are not kept either"
    assert status == "Usage counts are off." or status == ""


@live_browser
def test_withdrawing_from_the_footer_stops_counting_and_clears_the_keys():
    async def go():
        async with probe.Browser() as b:
            p = await visit(b, consent="granted")
            await click_cta(p)
            on = await state(p)
            await p.click("[data-consent-open]")
            await p.wait(200)
            reopened = await state(p)
            await p.click("[data-consent-decline]")
            await p.wait(200)
            off = await state(p)
            n = len(off["beacons"])
            await click_cta(p)
            after = await state(p)
            return on, reopened, off, n, after
    on, reopened, off, n, after = run(go())
    assert on["beacons"] and "weam_sid" in on["keys"]
    assert reopened["banner"] and reopened["active"].startswith("BUTTON:Accept"), "reopening moves focus into the choice"
    assert off["cookie"] == "denied" and off["keys"] == [] and not off["banner"]
    assert off["active"].startswith("BUTTON:Privacy choices"), "focus returns to the footer button that opened it"
    assert len(after["beacons"]) == n, "nothing is sent after withdrawing"


@live_browser
def test_escape_closes_a_reopened_banner_without_changing_the_choice():
    async def go():
        async with probe.Browser() as b:
            p = await visit(b, consent="granted")
            await p.click("[data-consent-open]")
            await p.press("Escape")
            await p.wait(200)
            return await state(p)
    s = run(go())
    assert s["cookie"] == "granted" and not s["banner"]


@live_browser
def test_global_privacy_control_means_no_without_a_banner():
    async def go():
        async with probe.Browser() as b:
            p = await visit(b, before="Object.defineProperty(navigator, 'globalPrivacyControl', {value: true});")
            await click_cta(p)
            s = await state(p)
            await p.click("[data-consent-open]")
            await p.wait(200)
            return s, await state(p)
    s, reopened = run(go())
    assert not s["banner"] and s["beacons"] == [] and s["keys"] == [] and s["cookie"] == "", "no banner, nothing sent, and no cookie is set on the visitor's behalf"
    assert reopened["banner"], "the visitor can still choose to allow counts from the footer"


REGIONS = {
    "united-kingdom": ("en-GB", "Europe/London", "en-GB,en;q=0.9"),
    "france": ("fr-FR", "Europe/Paris", "fr-FR,fr;q=0.9"),
    "canada": ("en-CA", "America/Toronto", "en-CA,en;q=0.9"),
    "united-states": ("en-US", "America/Los_Angeles", "en-US,en;q=0.9"),
}


@live_browser
@pytest.mark.parametrize("region", sorted(REGIONS))
def test_the_same_rules_apply_in_every_region(region):
    locale, tz, accept_language = REGIONS[region]

    async def go():
        async with probe.Browser() as b:
            p = await b.new_page(1280, 900, consent=None)
            await p.cdp.call("Emulation.setTimezoneOverride", timezoneId=tz)
            await p.cdp.call("Emulation.setLocaleOverride", locale=locale)
            await p.cdp.call("Network.setExtraHTTPHeaders", headers={"Accept-Language": accept_language})
            await p.goto(f"{BASE}/?nocache=1", settle_ms=800)
            await p.evaluate(SPY)
            first = await state(p)
            await click_cta(p)
            silent = await state(p)
            await p.click("[data-consent-accept]")
            await click_cta(p)
            counted = await state(p)
            return first, silent, counted
    first, silent, counted = run(go())
    assert first["banner"] and first["cookie"] == ""
    assert silent["beacons"] == [] and silent["keys"] == [], f"{region}: something was sent or stored before the visitor chose"
    assert counted["beacons"] and counted["cookie"] == "granted"


@live_browser
def test_the_banner_works_from_the_keyboard():
    async def go():
        async with probe.Browser() as b:
            p = await visit(b)
            await p.evaluate("document.querySelector('[data-consent-accept]').focus()")
            order = await p.evaluate("(() => { const els = [...document.querySelectorAll('[data-weam-consent] button, [data-weam-consent] a')]; return els.map(e => e.textContent.trim()); })()")
            await p.evaluate("document.querySelector('[data-consent-decline]').focus()")
            await p.press("Enter")
            await p.wait(200)
            return order, await state(p)
    order, s = run(go())
    assert order == ["Privacy notice", "Accept counts", "Decline"]
    assert s["cookie"] == "denied" and not s["banner"]


@live_browser
def test_the_banner_fits_a_320px_phone_and_both_buttons_can_be_tapped():
    async def go():
        async with probe.Browser() as b:
            p = await visit(b, path="/solutions/", width=320, mobile=True)
            return await p.evaluate("""JSON.stringify({over: document.documentElement.scrollWidth - document.documentElement.clientWidth, btns: [...document.querySelectorAll('.consent__btn')].map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height), r.left >= 0 && r.right <= innerWidth]; }),
                      banner: (r => [Math.round(r.top), Math.round(r.height), innerHeight])(document.querySelector('[data-weam-consent]').getBoundingClientRect())})""")
    s = json.loads(run(go()))
    assert s["over"] <= 0
    assert all(w >= 44 and h >= 44 and fits for w, h, fits in s["btns"]), s["btns"]
    assert s["banner"][1] < s["banner"][2] * 0.6, "the banner may not cover most of a small screen"


@live_browser
def test_the_banner_has_good_contrast_on_a_phone_and_a_desktop():
    async def go():
        out = []
        async with probe.Browser() as b:
            for width, mobile in ((1280, False), (390, True)):
                p = await visit(b, width=width, mobile=mobile)
                out.append([f for f in await p.contrast_failures("[data-weam-consent]") if not f.get("unknown")])
        return out
    assert run(go()) == [[], []]


# ---------------------------------------------------------------- Google Analytics (optional)

class ga_id:
    def __init__(self, value):
        self.value = value

    def __enter__(self):
        self.before = wp_cli("option", "get", "weam_settings", "--format=json", check=False)
        wp_cli("option", "update", "weam_settings", json.dumps({"ga_measurement_id": self.value}), "--format=json")

    def __exit__(self, *exc):
        if self.before:
            wp_cli("option", "update", "weam_settings", self.before, "--format=json")
        else:
            wp_cli("option", "delete", "weam_settings", check=False)


GA_STATE = "JSON.stringify({scripts: [...document.scripts].map(s => s.src).filter(s => s.includes('googletagmanager')), disabled: window['ga-disable-G-TEST123456'] === true, layer: (window.dataLayer || []).length})"


@live_browser
def test_google_analytics_loads_only_after_accept_and_stops_on_withdrawal():
    async def go():
        async with probe.Browser() as b:
            p = await visit(b)
            first = json.loads(await p.evaluate(GA_STATE))
            await p.click("[data-consent-accept]")
            await p.wait(400)
            accepted = json.loads(await p.evaluate(GA_STATE))
            await p.click("[data-consent-open]")
            await p.click("[data-consent-decline]")
            await p.wait(200)
            return first, accepted, json.loads(await p.evaluate(GA_STATE))
    with ga_id("G-TEST123456"):
        first, accepted, withdrawn = run(go())
    assert first["scripts"] == [] and first["layer"] == 0, "nothing is loaded before the visitor agrees"
    assert accepted["scripts"] == ["https://www.googletagmanager.com/gtag/js?id=G-TEST123456"]
    assert withdrawn["disabled"] is True


@live_browser
def test_google_analytics_stays_off_after_a_decline_and_without_an_id_and_with_a_bad_one():
    async def go(consent):
        async with probe.Browser() as b:
            p = await visit(b, consent=consent)
            await p.wait(300)
            return json.loads(await p.evaluate(GA_STATE))
    with ga_id("G-TEST123456"):
        denied = run(go("denied"))
    assert denied["scripts"] == [] and denied["layer"] == 0
    assert run(go("granted"))["scripts"] == [], "no id configured: nothing loads even when the visitor accepted"
    with ga_id("<script>alert(1)</script>"):
        bad = run(go("granted"))
    assert bad["scripts"] == [] and bad["layer"] == 0, "an id that is not G- and letters or digits is never used"
