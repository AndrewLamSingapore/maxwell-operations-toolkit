"""Read-only browser acceptance for the local Maxwell candidate; no commercial requests."""
import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

ORIGIN = "http://127.0.0.1:8765"
OUT = Path("maxwell-browser-evidence")
SECURITY_HEADERS = {h["key"].lower(): h["value"] for rule in json.loads(Path("vercel.json").read_text()).get("headers", []) if rule["source"] == "/(.*)" for h in rule["headers"]}
AXE_URL = ORIGIN + "/__audit_axe.js"
AXE_SOURCE = Path("/tmp/qa-axe/node_modules/axe-core/axe.min.js").read_text(encoding="utf-8")

async def main():
    OUT.mkdir(exist_ok=True)
    results = []
    async with async_playwright() as p:
        for engine in ("chromium", "webkit"):
            browser = await getattr(p, engine).launch()
            try:
                for scheme in ("light", "dark"):
                    for width in (320, 390, 768, 1440):
                        for path in ("/", "/workload.html", "/workload-zh.html"):
                            context = await browser.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme, reduced_motion="reduce", service_workers="block")
                            async def local_only(route):
                                if route.request.url == AXE_URL and route.request.method == "GET":
                                    await route.fulfill(status=200, content_type="application/javascript", body=AXE_SOURCE)
                                elif route.request.url.startswith(ORIGIN + "/") and route.request.method in ("GET", "HEAD"):
                                    response = await route.fetch(max_redirects=0)
                                    await route.fulfill(response=response, headers={**response.headers, **SECURITY_HEADERS})
                                else:
                                    await route.abort()
                            await context.route("**/*", local_only)
                            page = await context.new_page()
                            errors = []
                            await page.add_init_script("""() => { window.__cspViolations = []; document.addEventListener("securitypolicyviolation", e => window.__cspViolations.push({directive:e.effectiveDirective,disposition:e.disposition})); }""")
                            page.on("pageerror", lambda error: errors.append(str(error)))
                            slug = path.strip("/").replace(".html", "") or "home"
                            name = f"{engine}-{scheme}-{width}-{slug}"
                            row = {"browser":engine,"theme":scheme,"width":width,"path":path}
                            try:
                                response = await page.goto(ORIGIN + path)
                                assert response and response.ok
                                for key, value in SECURITY_HEADERS.items():
                                    assert (await response.header_value(key)) == value, key
                                await page.locator("h1").wait_for()
                                await page.evaluate("document.fonts.ready")
                                row["overflow_px"] = await page.evaluate("Math.max(0,document.documentElement.scrollWidth-innerWidth)")
                                assert row["overflow_px"] <= 1, row
                                if path == "/":
                                    await page.locator("a[href='./workload.html']").click()
                                    assert page.url.endswith("/workload.html")
                                    await page.go_back()
                                    await page.locator("h1").wait_for()
                                else:
                                    out = page.locator("#workload-result")
                                    await out.wait_for()
                                    before = await out.inner_text()
                                    assert before.strip()
                                    await page.locator("[name=cartons]").fill("1000")
                                    assert await out.inner_text() != before
                                    await page.locator("[name=skus]").fill("1001")
                                    invalid = await out.inner_text()
                                    await page.locator("[name=skus]").fill("20")
                                    assert await out.inner_text() != invalid
                                    await page.locator("[name=special]").check()
                                    assert await page.locator("#crew-rows tr").count() > 0
                                    await page.locator("button[type=submit]").click()
                                    assert await out.inner_text()
                                assert await page.locator("main details").count() == 0, "Expandable public content"
                                concealed = await page.locator("main").evaluate("""root => [...root.querySelectorAll('h1,h2,h3,h4,p,li,dt,dd,figcaption,label')].filter(el => {
                                  if (!el.textContent.trim() || el.closest('.sr-only,.visually-hidden,svg')) return false;
                                  for (let n=el;n;n=n.parentElement) {
                                    const s=getComputedStyle(n);
                                    if (n.hidden || n.getAttribute('aria-hidden')==='true' || s.display==='none' || ['hidden','collapse'].includes(s.visibility) || s.contentVisibility==='hidden' || Number(s.opacity)===0) return true;
                                  }
                                  return false;
                                }).map(el=>el.textContent.trim().slice(0,100))""")
                                row["concealed_public_content"] = concealed
                                assert not concealed, concealed
                                await page.add_script_tag(url=AXE_URL)
                                findings = await page.evaluate("""async () => {
                                  const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}});
                                  return {violations:r.violations.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)})),incomplete:r.incomplete.map(v=>v.id)};
                                }""")
                                row["accessibility"] = findings
                                row["controls"] = await page.evaluate("""() => [...document.querySelectorAll('button,input:not([type=checkbox]),.button')].filter(e=>e.getClientRects().length).map(e=>({tag:e.tagName,font:parseFloat(getComputedStyle(e).fontSize),height:e.getBoundingClientRect().height}))""")
                                assert all(c["font"] >= 16 and c["height"] >= 44 for c in row["controls"]), row["controls"]
                                assert not findings["violations"], findings["violations"]
                                assert not errors, errors
                                row["csp_violations"] = await page.evaluate("window.__cspViolations || []")
                                assert not row["csp_violations"], row["csp_violations"]
                                row["passed"] = True
                            except Exception as exc:
                                row["passed"] = False
                                row["error"] = str(exc)[:2000]
                            finally:
                                try:
                                    await page.screenshot(path=OUT / (name + ".png"),full_page=True,animations="disabled",timeout=15000)
                                except Exception as exc:
                                    row["passed"] = False
                                    row["screenshot_error"] = str(exc)[:300]
                                results.append(row)
                                print(json.dumps(row,ensure_ascii=True),flush=True)
                                await context.close()
            finally:
                await browser.close()
    report={"scope":"Local candidate, not deployed production or WCAG certification", "passed":sum(r["passed"] for r in results),"total":len(results),"results":results}
    (OUT / "report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("MAXWELL_BROWSER_SUMMARY",report["passed"],"/",report["total"])
    if report["passed"] != 48 or report["total"] != 48:
        raise SystemExit(1)

if __name__=="__main__":
    asyncio.run(main())
