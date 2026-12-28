from pathlib import Path

from playwright.sync_api import Error, sync_playwright

from models import WorkItem


def fetch_documents(groups: dict, portals: dict, folder: Path, show: bool = True) -> int:
    """Sign in once per group and download each document. Returns the sign-in count."""
    folder.mkdir(parents=True, exist_ok=True)
    sign_ins = 0
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=not show)
        for (address, client), items in groups.items():
            portal = portals[address]
            page = browser.new_context().new_page()
            page.set_default_timeout(5000)
            try:
                sign_in(page, portal["url"], portal["logins"][client])
                sign_ins += 1
            except Error:
                send_to_review(items, "Could not sign in")
                continue
            for item in items:
                try:
                    item.document = download(page, item.letter.access_code, folder)
                except Error:
                    send_to_review([item], "Document not found on the portal")
        browser.close()
    return sign_ins


def sign_in(page, url: str, login: dict) -> None:
    page.goto(url)
    page.get_by_label("Username").fill(login["username"])
    page.get_by_label("Password").fill(login["password"])
    page.get_by_role("button", name="Sign in").click()
    page.get_by_text("Signed in for").wait_for()


def download(page, code: str, folder: Path) -> str:
    page.get_by_label("Access code").fill(code)
    page.get_by_role("button", name="Find document").click()
    with page.expect_download() as waiting:
        page.get_by_role("link", name="Download document").click()
    path = folder / f"{code}.txt"
    waiting.value.save_as(path)
    return path.name


def send_to_review(items: list[WorkItem], reason: str) -> None:
    for item in items:
        item.route, item.reason = "review", reason