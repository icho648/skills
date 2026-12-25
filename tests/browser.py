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

    def check_decision(record):
        expect(el("#decisionTitle")).to_contain_text(record.get("grade", "核心"))
        expect(el("#decision .tradeoff")).to_have_text(record["tradeoff"])
        expect(el("#decision .advice")).to_have_text(record["advice"])
        expect(el("#decision .advice")).to_be_visible()
        assert el("#drawer").evaluate("d=>d.scrollWidth <= d.clientWidth")

    def shot(name):
        page.screenshot(path=OUT / (name + ".png"), full_page=True)

    expect(el("#flow")).to_be_visible()
    expect(el("#map")).to_be_hidden()
    expect(el("nav a")).to_have_count(4)
    expect(el("#flow .step")).to_have_count(4)
    active = {
        n for n, item in SKILLS.items() if item["invocation"] in {"workflow", "handoff"}
    }
    links = el('.pipeline a[href^="#skill/"]').evaluate_all(
        "els => els.map(a => a.hash)"
    )
    assert sorted(links) == sorted("#skill/" + name for name in active)
    indirect = el(
        ".lane:has(.step[href='#skill/verify']) .delegated .branches a"
    ).evaluate_all("els=>els.map(a=>a.hash)")
    assert indirect == [
        "#skill/code-review",
        "#skill/blast-radius",
        "#skill/check-edge-cases",
        "#skill/verification-kit",
    ]
    assert set(indirect) == {
        "#skill/" + n for n, item in SKILLS.items() if item["invocation"] == "handoff"
    }
    assert len(set(links) - set(indirect)) == 7
    expect(el("#handoffTitle")).to_have_text("verify 按需间接调用")
    expect(el(".returnLine")).to_contain_text("不再派发")
    expect(el(".evidenceLine")).to_contain_text("证据")
    expect(el(".handoffExample div")).to_have_text("verify → blast-radius")
    fits()
    shot("flow-mobile" if mobile else "flow")
    for url in links:
        name = url.split("/")[-1]
        opener = el(f'.pipeline a[href="{url}"]')
        opener.click()
        expect(el("#detailTitle")).to_contain_text(name)
        expect(el("#detail .trigger")).to_have_text(SKILLS[name]["trigger"])
        if name == "verify":
            el(".notes summary").click()
            expect(el(".relation a")).to_have_count(5)
            el('.relation a[href="#skill/blast-radius"]').click()
            expect(el("#detailTitle")).to_contain_text("blast-radius")
        page.keyboard.press("Escape")
        expect(el("#drawer")).to_be_hidden()
        expect(opener).to_be_focused()
    el("#flowMethods summary").click()
    expect(el(".methodGrid")).to_be_visible()
    expect(el(".methodGrid")).to_contain_text("明确要求专项评测")
    fits()
    method_links = el("#flowMethods a")
    expect(method_links).to_have_count(12)
    for ref in method_links.all():
        hash_value = ref.get_attribute("href")
        prefix, name, path = hash_value.split("/")
        ref.click()
        expect(el("#drawer")).to_be_visible()
        if prefix == "#skill":
            expect(el("#detailTitle")).to_contain_text(name)
            expect(el("#file")).to_have_value(path.replace("%2F", "/"))
        else:
            expect(el(".review #detailTitle")).to_have_text(path)
        page.keyboard.press("Escape")
        expect(el("#drawer")).to_be_hidden()
        expect(ref).to_be_focused()
    el("#flowMethods summary").click()
    expect(el("#autoCount")).to_have_text("25")
    expect(el("#intentCount")).to_have_text("14")
    expect(el("#manualCount")).to_have_text("3")
    expect(el("#libraryCount")).to_have_text("28")
    phases = ["澄清需求", "调研与设计", "开发与重构", "审查与验收", "交接与复盘", "随时可用"]
    for anchor in ("manual-only", "intents"):
        el(f'.manualJump[href="#{anchor}"]').click()
        expect(el(f"#{anchor}")).to_be_in_viewport()
        page.goto("about:blank")
        page.goto(URL + "#" + anchor)
        expect(el(f"#{anchor}")).to_be_in_viewport()
    manual = [n for n, item in SKILLS.items() if item["invocation"] == "manual"]
    assert el("#manualShortcuts a").evaluate_all("els=>els.map(a=>a.hash)") == [
        "#skill/" + n for n in manual
    ]
    areas = el(".phaseArea")
    expect(areas).to_have_count(len(phases))
    fits()
    page.screenshot(path=OUT / ("timing-mobile.png" if mobile else "timing.png"))
    if mobile:
        expect(el("#areaJumps a")).to_have_count(len(phases))
        el("#areaJumps a").nth(3).click()
        expect(el("#phase-3")).to_be_in_viewport()
        expect(el("#phase-3")).to_be_focused()
        expect(el(".phaseArea a:visible")).to_have_count(28)
        page.go_back()
        expect(el("#intentTitle")).to_be_in_viewport()
    seen = []
    for i, phase in enumerate(phases):
        area = areas.nth(i)
        expect(area.locator("h3")).to_contain_text(phase)
        for opener in area.locator("a:visible").all():
            name = opener.get_attribute("href").split("/")[-1]
            seen.append(name)
            item = SKILLS[name]
            assert item["manualPhase"] == phase
            expect(opener.locator("strong")).to_have_text(item["when"])
            expect(opener.locator("code")).to_have_text("/" + name)
            expect(opener.locator("small")).to_have_class(item["invocation"])
            opener.scroll_into_view_if_needed()
            position = page.evaluate("scrollY")
            opener.click()
            expect(el("#detailTitle")).to_contain_text(name)
            expect(el("#detail .trigger")).to_have_text(item["trigger"])
            expect(el("#detail .when")).to_contain_text(item["when"])
            page.keyboard.press("Escape")
            expect(el("#drawer")).to_be_hidden()
            expect(opener).to_be_focused()
            assert abs(page.evaluate("scrollY") - position) < 2, name
    assert sorted(seen) == sorted(SKILLS)
    el(".manualLink a").click()
    expect(el("#map")).to_be_visible()
    expect(el("#flow")).to_be_hidden()
    expect(el("#stages .tag")).to_have_count(28)
    expect(el("#stages .auto")).to_have_count(25)
    fits()
    shot("mobile" if mobile else "desktop")
    sources = json.loads(
        (ROOT / "upstream/sources.lock.json").read_text(encoding="utf-8")
    )
    decisions = json.loads(
        (ROOT / "catalog/selection.json").read_text(encoding="utf-8")
    )
    for key, src in sources.items():
        box = el("#" + key)
        expect(box.locator(".originTitle a")).to_have_attribute(
            "href", "https://github.com/" + src["repo"]
        )
        names = [p.split("/")[-2] for p in src["inventory"] if p in decisions]
        expected = sorted(f"#review/{key}/{name}" for name in names)
        assert (
            sorted(
                box.locator(".bubble").evaluate_all("items => items.map(a => a.hash)")
            )
            == expected
        )
        if mobile:
            box.locator(".expand").click()
            expect(el(".pool:visible")).to_have_count(1)
        expect(box.locator(".cluster:visible")).to_have_count(4)
        for stage in ("design", "implementation", "review", "shared"):
            group = box.locator(f'.cluster[data-stage="{stage}"]')
            count = sum(
                decisions[p]["stage"] == stage
                for p in src["inventory"]
                if p in decisions
            )
            expect(group.locator("h3 span")).to_have_text(str(count))
            expect(group.locator(".bubble")).to_have_count(count)
            if not mobile and stage != "shared":
                mid = "e => e.getBoundingClientRect().top + e.getBoundingClientRect().height / 2"
                axis_y = el(f'.stage[data-stage="{stage}"] h3').evaluate(mid)
                assert abs(group.locator("h3").evaluate(mid) - axis_y) < 2
            preview = group.locator(".bubble:visible").count()
            if preview < count:
                group.locator(".more").click()
                expect(group.locator(".bubble:visible")).to_have_count(count)
                group.locator(".more").click()
                expect(group.locator(".bubble:visible")).to_have_count(preview)
        expect(box.locator(".priority[hidden]")).to_have_count(0)
        expect(box.locator('[data-stage="shared"] .bubble:visible')).to_have_count(0)
        box.locator("input").fill("no-such-skill")
        expect(box.locator(".bubbles p")).to_be_visible()
        term = "teach" if key == "mattpocock" else "unslop"
        box.locator("input").fill(term)
        opener = box.locator(f'a[href="#review/{key}/{term}"]')
        opener.click()
        expect(el("#drawer")).to_be_visible()
        expect(el("#detailTitle")).to_have_text(term)
        path = next(p for p in src["inventory"] if p.endswith(f"/{term}/SKILL.md"))
        expect(el("#detail .out")).to_have_attribute(
            "href", f"https://github.com/{src['repo']}/blob/{src['commit']}/{path}"
        )
        expect(el(".review > p")).to_have_text(decisions[path]["reason"])
        check_decision(decisions[path])
        expect(el("#context")).to_contain_text("跨阶段通用")
        fits()
        page.mouse.click(3, 3)
        expect(el("#drawer")).to_be_hidden()
        expect(opener).to_be_focused()
        expect(box.locator("input")).to_have_value(term)
        box.locator("input").fill("")
        expect(opener).to_be_hidden()
        if key == "poteto":
            expand_group = box.locator('[data-stage="implementation"] .more')
            expand_group.click()
            # This tdd is not the Matt Pocock skill on the axis.
            box.locator('a[href="#review/poteto/tdd"]').click()
            expect(el(".review")).to_be_visible()
            check_decision(decisions["pstack/skills/tdd/SKILL.md"])
            page.screenshot(
                path=OUT / ("mobile-decision.png" if mobile else "decision.png")
            )
            page.keyboard.press("Escape")
            expect(el("#drawer")).to_be_hidden()
            expect(expand_group).to_have_attribute("aria-expanded", "true")
            expand_group.click()
            if mobile:
                box.locator(".originTitle").evaluate("e=>e.scrollIntoView()")
                page.screenshot(path=OUT / "mobile-bubbles.png")
                box.locator(".expand").click()
        fits()
    groups = []
    expect(el("#options button")).to_have_text(["全部", *phases])
    for i, phase in enumerate(["全部", *phases]):
        count = sum(item["manualPhase"] == phase for item in SKILLS.values())
        el("#options button").nth(i).click()
        expect(el("#stages .hot")).to_have_count(count)
        expect(el("#stages .dim")).to_have_count(28 - count if i else 0)
        fits()
        groups.extend(el("#stages .hot").evaluate_all("els=>els.map(a=>a.hash)"))
        if mobile and i:
            expect(el("#stages .tag:visible")).to_have_count(count)
        if i == 4 and not mobile:
            shot("workflow")
    assert sorted(groups) == sorted("#skill/" + n for n in SKILLS)
    opener = el('#stages a[href="#skill/ketchup"]')
    opener.scroll_into_view_if_needed()
    pos = page.evaluate("scrollY")
    opener.click()
    expect(el("#map")).to_be_visible()
    expect(el("#drawer")).to_be_visible()
    page.go_back()
    expect(el("#drawer")).to_be_hidden()
    expect(opener).to_be_focused()
    assert abs(page.evaluate("scrollY") - pos) < 2
    expect(el("#options button").last).to_have_attribute("aria-pressed", "true")
    expect(el("#stages .hot")).to_have_count(4)
    el("#options button").first.click()
    urls = []
    for n in SKILLS:
        el('#map a[href="#skill/' + n + '"]').click()
        expect(el("#detail .intro h2")).to_contain_text(n)
        item = SKILLS[n]
        src = sources[item["source"]]
        expect(el("#detailTitle")).to_contain_text(item["title"])
        expect(el("#message")).to_have_text("/" + n + " " + item["example"])
        expect(el("#response")).to_have_text(item["response"])
        check_decision(item)
        refs = el("#references a").evaluate_all("els=>els.map(a=>a.hash)")
        assert len(refs) == len(item["documents"]) - 1
        urls.extend(refs)
        expect(el(".origins a")).to_have_count(len(item["origins"]))
        expect(el("#detail .trigger")).to_have_text(item["trigger"])
        expect(el(".reply a")).to_have_attribute(
            "href",
            f"https://github.com/{src['repo']}/blob/{src['commit']}/{item['demoRef']}",
        )
        expect(el(".notes dl")).to_be_hidden()
        if n == "in-your-own-words":
            page.screenshot(
                path=OUT / ("mobile-drawer.png" if mobile else "drawer.png")
            )
            el("#prefix").click()
            expect(el("#command")).to_have_text("$" + n)
            el("#copy").click()
            expect(el("#copy")).not_to_have_text("复制")
            el("#prefix").click()
            el("#why").click()
            expect(el("#decision")).to_be_focused()
            expect(el("#decisionTitle")).to_be_in_viewport()
            el(".notes summary").click()
            expect(el(".notes dl")).to_be_visible()
            el(".notes summary").click()
        el("#jump").click()
        expect(el("#reader")).to_be_in_viewport()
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
            el("#jump").click()
            page.screenshot(path=OUT / "comparison.png")
        assert el("#drawer").evaluate("d => d.scrollWidth <= d.clientWidth")
        el("#close").click()
        expect(el("#drawer")).to_be_hidden()
    el("#options button").nth(1).click()
    el("#search").fill("verification-kit")
    expect(el("#results .tag")).to_have_count(0)
    el("#clearFilters").click()
    expect(el("#atlas")).to_be_visible()
    el("#search").fill("grilling")
    expect(el("#results .tag").first).to_contain_text("grilling")
    el("#results .tag").first.click()
    expect(el("#drawer")).to_be_visible()
    page.keyboard.press("Escape")
    expect(el("#drawer")).to_be_hidden()
    expect(el("#search")).to_have_value("grilling")
    el("#search").fill("")
    el("#stage").select_option("review")
    el("#source").select_option("poteto")
    expect(el("#results .tag")).to_have_count(
        sum(i["stage"] == "review" and i["source"] == "poteto" for i in SKILLS.values())
    )
    fits()
    el("#value").select_option("工程保障")
    expect(el("#results .tag")).to_have_count(
        sum(
            i["stage"] == "review" and i["source"] == "poteto" and i["value"] == "工程保障"
            for i in SKILLS.values()
        )
    )
    el("#clearFilters").click()
    expect(el("#value")).to_have_value("")
    for group in {i["value"] for i in SKILLS.values()}:
        el("#value").select_option(group)
        expected = [i for i in SKILLS.values() if i["value"] == group]
        expect(el("#results .card")).to_have_count(len(expected))
        expect(el("#results .valueNote").first).to_contain_text(expected[0]["valueReason"])
        fits()
    el("#value").select_option("工程保障")
    el('#results a[href="#skill/verify"]').click()
    expect(el("#detail .valueNote")).to_contain_text(SKILLS["verify"]["valueReason"])
    page.keyboard.press("Escape")
    expect(el("#drawer")).to_be_hidden()
    expect(el("#value")).to_have_value("工程保障")
    el('nav a[href="#selection"]').click()
    expect(el(".choice")).to_have_count(102)
    el("#find").fill("tdd")
    expect(el(".choice a:first-child").first).to_have_text("tdd")
    expect(el(".choice a:first-child").nth(1)).to_have_text("tdd")
    el("#find").fill(SKILLS["tdd"]["tradeoff"])
    expect(el('.choice a[href="#skill/tdd"]')).to_be_visible()
    el("#find").fill(decisions["pstack/skills/tdd/SKILL.md"]["advice"])
    expect(el('.choice a[href="#review/poteto/tdd"]')).to_be_visible()
    el("#find").fill("")
    for stage in ("shared", "design", "implementation", "review"):
        count = sum(
            (decisions[path] if path in decisions else SKILLS[path.split("/")[-2]])[
                "stage"
            ]
            == stage
            for src in sources.values()
            for path in src["inventory"]
        )
        el("#choiceStage").select_option(stage)
        expect(el(".choice")).to_have_count(count)
    el("#grade").select_option("融合")
    expect(el(".choice")).to_have_count(
        sum(v["grade"] == "融合" and v["stage"] == "review" for v in decisions.values())
    )
    el("#choiceStage").select_option("")
    expect(el(".choice")).to_have_count(
        sum(v["grade"] == "融合" for v in decisions.values())
    )
    fits()
    el('nav a[href="#guide"]').click()
    for idx in range(el("#chapters button").count()):
        el("#chapters button").nth(idx).click()
        expect(el("#manual h1").first).to_be_visible()
        fits()
    el('[data-page="evaluation"]').click()
    expect(el("#manual h1").first).to_contain_text("开源评测")
    expect(el("#manual table").first.locator("tbody tr")).to_have_count(6)
    expect(el("#manual")).to_contain_text("SkillsBench")
    expect(el("#manual")).to_contain_text("$eval-skills")
    expect(el("#manual")).to_contain_text("动态题")
    expect(el("#manual")).to_contain_text("条件自动")
    expect(el("#evalTarget option")).to_have_count(28)
    for key in SKILLS:
        el("#evalTarget").select_option(key)
        expect(el("#evalRoute")).to_contain_text("反例")
        expect(el("#evalRoute .valueNote")).to_contain_text(SKILLS[key]["valueReason"])
        fits()
    el("#evalTarget").select_option("research")
    expect(el("#evalRoute")).to_contain_text("无直接适用")
    el("#evalTarget").select_option("handoff")
    expect(el("#evalRoute")).to_contain_text("Handoff Debt")
    fits()
    el('[data-page="findings"]').click()
    expect(el("#manual h1").first).to_contain_text("28 个技能")
    expect(el("#manual table tbody tr")).to_have_count(28)
    fits()
    el('nav a[href="#map"]').click()
    expect(el("#value")).to_have_value("工程保障")
    el("#clearFilters").click()
    expect(el("#atlas")).to_be_visible()
    fits()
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
    el("#close").click()
    expect(el("#drawer")).to_be_hidden()
    expect(el("#map")).to_be_visible()
    el('#stages a[href="#skill/to-tickets"]').click()
    el(".notes summary").click()
    el("#references a").first.click()
    expect(el("#file")).to_have_value("references/to-spec.md")
    el("#file").select_option("SKILL.md")
    expect(el("#file")).to_have_value("SKILL.md")
    el("#close").click()
    expect(el("#drawer")).to_be_hidden()
    expect(el("#map")).to_be_visible()
    for alias in ("catalog", "graph"):
        page.goto(URL + "#" + alias)
        expect(el("#map")).to_be_visible()
    el("#theme").click()
    expect(el("html")).to_have_class("dark")
    el('nav a[href="#flow"]').click()
    expect(el("#flow")).to_be_visible()
    fits()
    if not mobile:
        shot("dark")
    page.goto(URL + "#skill/tdd")
    page.reload()
    expect(el("#detailTitle")).to_contain_text("tdd")
    el("#close").click()
    expect(el("#drawer")).to_be_hidden()
    expect(el("#flow")).to_be_visible()
    for key, src in sources.items():
        for path in src["inventory"]:
            if path in decisions:
                name = path.split("/")[-2]
                page.evaluate("hash=>location.hash=hash", f"#review/{key}/{name}")
                expect(el(".review #detailTitle")).to_have_text(name)
                check_decision(decisions[path])
    for alias, new, ref in [
        ("to-spec", "to-tickets", "to-spec.md"),
        (
            "create-verification-skill",
            "verification-kit",
            "create-verification-skill.md",
        ),
    ]:
        page.evaluate("hash=>location.hash=hash", "#skill/" + alias)
        expect(el("#detailTitle")).to_contain_text(new)
        expect(el("#file")).to_have_value("references/" + ref)
    assert not errors, errors
    print(
        "mobile" if mobile else "desktop",
        len(urls),
        "reference links; 28 bilingual skills; 102 decisions; 7 workflow + 4 indirect + 14 intent + 3 manual-only; 12 method links; 6 manual areas; no network",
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
