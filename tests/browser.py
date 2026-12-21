"""Run against the actual offline deliverable in Chromium."""

import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts"
OUT.mkdir(exist_ok=True)
URL = (ROOT / "docs/index.html").as_uri()
SKILLS = json.loads((ROOT / "catalog/skills.json").read_text(encoding="utf-8"))


def check(page, mobile):
    page.set_default_timeout(3500)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on(
        "request",
        lambda req: errors.append(req.url) if req.url.startswith("http") else None,
    )
    page.goto(URL)
    el = page.locator

    def fits():
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
            page.url
        )

    def shot(name):
        page.screenshot(path=OUT / (name + ".png"), full_page=True)

    expect(el("#stages .tag")).to_have_count(14)
    fits()
    shot("mobile" if mobile else "desktop")
    for i, count in enumerate([0, 0, 3, 1, 5, 2, 3, 1, 3]):
        el("#options button").nth(i).click()
        expect(el("#stages .hot")).to_have_count(count)
        expect(el("#stages .dim")).to_have_count(14 - count if i else 0)
        fits()
        if i == 4 and not mobile:
            shot("workflow")
    el("#options button").first.click()
    for n in SKILLS:
        el('#map a[href="#skill/' + n + '"]').click()
        expect(el("#detail .intro h2")).to_contain_text(n)
        el('[data-mode="zh"]').click()
        expect(el("#reader .raw")).to_have_text(
            (ROOT / "skills" / n / "SKILL.md").read_text(encoding="utf-8")
        )
        el('[data-mode="en"]').click()
        expect(el("#reader .raw")).to_contain_text("description:")
        el('[data-mode="both"]').click()
        expect(el("#reader article")).to_have_count(2)
        fits()
        if n == "grilling" and not mobile:
            shot("comparison")
        el(".detailnav a").click()
    el('nav a[href="#catalog"]').click()
    el("#search").fill("grilling")
    expect(el("#results .tag").first).to_contain_text("grilling")
    el("#search").fill("")
    el("#stage").select_option("review")
    el("#source").select_option("poteto")
    expect(el("#results .tag")).to_have_count(2)
    fits()
    el('nav a[href="#selection"]').click()
    expect(el(".choice")).to_have_count(
        len(SKILLS)
        + len(json.loads((ROOT / "catalog/selection.json").read_text(encoding="utf-8")))
    )
    el("#grade").select_option("优先")
    expect(el(".choice")).to_have_count(5)
    fits()
    el('nav a[href="#guide"]').click()
    for idx in range(5):
        el("#chapters button").nth(idx).click()
        expect(el("#manual h1").first).to_be_visible()
        fits()
    el('nav a[href="#graph"]').click()
    expect(el(".edge")).to_have_count(14)
    fits()
    urls = el(".edge a:not(.tag)").evaluate_all("els=>els.map(e=>e.hash)")
    assert len(urls) == sum(
        1 for path in (ROOT / "skills").rglob("*.md") if path.name != "SKILL.md"
    )
    for url in urls:
        page.evaluate("hash=>location.hash=hash", url)
        expect(el("#file")).to_have_value(
            page.evaluate("decodeURIComponent(location.hash.split('/')[2])")
        )
        expect(el("#reader article")).to_have_count(2)
        fits()
        assert page.evaluate("""() => [...document.querySelectorAll('#reader a')].every(a => {
          if (a.protocol === 'https:') return true;
          const [, name, path] = a.hash.split('/');
          return path && Object.hasOwn(skills[name].files,decodeURIComponent(path));
        })""")
    el("#theme").click()
    expect(el("html")).to_have_class("dark")
    assert not errors, errors
    print(
        "mobile" if mobile else "desktop",
        len(urls),
        "reference links; 14 bilingual skills; 8 paths; no network",
    )


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in [1440, 390]:
            check(
                browser.new_page(
                    viewport={"width": width, "height": 960},
                    color_scheme="light",
                    offline=True,
                ),
                width < 500,
            )
        browser.close()
