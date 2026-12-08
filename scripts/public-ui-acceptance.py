"""Read-only browser acceptance for the local Maxwell candidate; no commercial requests."""
import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

ORIGIN = "http://127.0.0.1:8765"
OUT = Path("maxwell-browser-evidence")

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
                                if route.request.url.startswith(ORIGIN + "/") and route.request.method in ("GET", "HEAD"):
                                    await route.continue_()
                                else:
                                    await route.abort()
                            await context.route("**/*", local_only)
                            page = await context.new_page()
                            errors = []
                            page.on("pageerror", lambda error: errors.append(str(error)))
                            slug = path.strip("/").replace(".html", "") or "home"
                            name = f"{engine}-{scheme}-{width}-{slug}"
                            row = {"browser":engine,"theme":scheme,"width":width,"path":path}
                            try:
                                response = await page.goto(ORIGIN + path)
                                assert response and response.ok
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
                                await page.add_script_tag(path="/tmp/qa-axe/node_modules/axe-core/axe.min.js")
                                findings = await page.evaluate("""async () => {
                                  const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}});
                                  return {violations:r.violations.map(v=>({id:v.id,targets:v.nodes.map(n=>n.target)})),incomplete:r.incomplete.map(v=>v.id)};
                                }""")
                                row["accessibility"] = findings
                                row["controls"] = await page.evaluate("""() => [...document.querySelectorAll('button,input:not([type=checkbox]),.button')].filter(e=>e.getClientRects().length).map(e=>({tag:e.tagName,font:parseFloat(getComputedStyle(e).fontSize),height:e.getBoundingClientRect().height}))""")
                                assert all(c["font"] >= 16 and c["height"] >= 44 for c in row["controls"]), row["controls"]
                                assert not findings["violations"], findings["violations"]
                                assert not errors, errors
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
