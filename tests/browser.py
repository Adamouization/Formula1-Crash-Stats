"""Optional end-to-end smoke tests. Start the Django server before running."""
import os

from playwright.sync_api import expect, sync_playwright


def exercise(browser, width):
    mobile = width < 600
    context = browser.new_context(
        viewport={"width": width, "height": 900}, has_touch=mobile, is_mobile=mobile
    )
    page = context.new_page()
    failures = []
    page.on("pageerror", lambda error: failures.append(str(error)))
    page.on("response", lambda r: failures.append(r.url) if r.status >= 400 else None)
    page.goto(os.getenv("PREVIEW", "http://127.0.0.1:8147/"), wait_until="networkidle")
    get = page.locator
    activate = page.tap if mobile else page.click
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.get_by_role("link", name="F1 DNF Stats", exact=True)).to_be_visible()
    expect(get(".hero h1")).to_have_text("Formula 1 DNF Stats")
    expect(get('a[download], a[href*="seasons.csv"]')).to_have_count(0)
    expect(get(".bar")).to_have_count(77)
    if not mobile:
        get(".bar").first.hover()
        expect(get(".tip")).to_contain_text("1950 · 63")
        get(".bar").first.press("End")
        page.keyboard.press("Enter")
        expect(get("#drivers .record")).to_have_count(79)
        page.keyboard.press("Escape")
    activate('[data-metric="race"]')
    activate('[data-group="other"]')
    activate("#trend")
    expect(get(".plot polyline")).to_have_count(1)
    get("#start").select_option("2022")
    expect(get(".bar")).to_have_count(5)
    expect(get(".bar").last).to_have_attribute(
        "aria-label", "2026 · 1.00 DNFs per race. Crashes: 0.91. Spins: 0.09. "
        "5-year avg: 1.11. Open season"
    )
    activate(".bar:last-of-type")
    expect(get("#drivers .record")).to_have_count(79)
    get("#details input").fill("Abu Dhabi")
    expect(get("#drivers .record")).to_have_count(3)
    activate("#earlier")
    expect(get("#drivers .record")).to_have_count(46)
    activate("#details form button")
    activate("#reset")
    activate("#next")
    expect(get("#results")).to_contain_text("11–20")
    activate('[data-key="dnf"]')
    expect(get("tbody tr").first).to_contain_text("218")
    get("#year").fill("1950")
    expect(get("tbody tr")).to_have_count(1)
    activate("tbody button")
    expect(get("#drivers .record")).to_have_count(63)
    activate("#details form button")
    activate("nav a[href='#methodology']")
    expect(get("#methodology")).to_be_visible()
    activate("#methodology form button")
    switch = page.get_by_role("switch", name="Original website")
    expect(switch).not_to_be_checked()
    activate("#switch-view")
    expect(get("#original")).to_be_in_viewport()
    expect(get(".brand")).to_be_hidden()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(get("#year")).to_have_value("1950")
    get("#year").fill("")
    expect(get("tbody tr")).to_have_count(15)
    get("#length").select_option(label="All")
    expect(get("tbody tr")).to_have_count(77)
    activate('[data-key="year"]')
    expect(get("tbody tr").first.locator("td")).to_have_text([
        "2026 ↗", "23", "79", "21", "2", "56", "3.43", "416", "2", "0", "9", "0", "0", "0", "0"
    ])
    activate("tbody button")
    expect(get("#drivers .record")).to_have_count(79)
    activate("#details form button")
    get("#start").select_option("2022")
    expect(get(".bar")).to_have_count(5)
    expect(get("tbody tr")).to_have_count(5)
    activate(".bar:last-of-type")
    expect(get("#drivers .record")).to_have_count(79)
    activate("#details form button")
    activate("#reset")
    for section in ("help", "about", "privacy"):
        activate(f"#original a[href='#{section}']")
        expect(get(f"#{section} h2")).to_be_in_viewport()
        activate(f"#{section} a[href='#original']")
        expect(get("#original")).to_be_in_viewport()
    page.reload()
    expect(get("#original")).to_be_visible()
    activate('[data-key="dns"]')
    expect(switch).to_be_checked()
    activate("#switch-view")
    expect(get(".brand")).to_be_in_viewport()
    expect(get("#help")).to_be_hidden()
    expect(get("tbody tr")).to_have_count(10)
    expect(get("tbody tr").first.locator("td")).to_have_count(8)
    expect(get("tbody tr").first).to_contain_text("2026")
    page.go_back()
    expect(get("#original")).to_be_visible()
    expect(switch).to_be_checked()
    page.go_forward()
    expect(switch).not_to_be_checked()
    expect(get(".brand")).to_be_visible()
    assert not failures, failures
    context.close()
    print(f"Passed at {width}px")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        chromium = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        for viewport in (1440, 390, 320):
            exercise(chromium, viewport)
        chromium.close()
