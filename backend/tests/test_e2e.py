"""Browser test of the critical journey (PRD acceptance scenarios 1, 2 and 6):

a guest follows a studio link, builds a plan, is asked to register before it can be
saved, registers, and the saved geometry survives a reload and is visible to the designer.

Starts the backend and the static frontend itself unless they are already running.
"""

import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

from tests.conftest import needs_supabase, unique_email

BACKEND = Path(__file__).resolve().parents[1]
FRONTEND = BACKEND.parent / "frontend"
SITE = "http://127.0.0.1:5500"

pytestmark = [
    needs_supabase,
    pytest.mark.skipif(not (FRONTEND / "js" / "config.js").exists(), reason="frontend/js/config.js missing"),
]


def _listening(port: int) -> bool:
    with socket.socket() as probe:
        probe.settimeout(0.3)
        return probe.connect_ex(("127.0.0.1", port)) == 0


def _serve(port: int, command: list[str], cwd: Path):
    if _listening(port):
        return None
    process = subprocess.Popen(command, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.monotonic() + 30
    while not _listening(port):
        if process.poll() is not None or time.monotonic() > deadline:
            process.kill()
            raise RuntimeError(f"Could not start server on port {port}")
        time.sleep(0.2)
    return process


@pytest.fixture(scope="module")
def servers():
    started = [
        _serve(8000, [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"], BACKEND),
        _serve(5500, [sys.executable, "-m", "http.server", "5500", "--bind", "127.0.0.1"], FRONTEND),
    ]
    yield
    for process in started:
        if process:
            process.terminate()
            process.wait(timeout=10)  # or the next module could find the dying server still listening


def metric(page, name: str) -> str:
    return page.locator(f"[data-metric={name}]").inner_text().strip()


def overflows(page) -> bool:
    return page.evaluate("document.documentElement.scrollWidth > window.innerWidth")


def downloaded_png(page) -> str:
    """Clicks Download PNG, checks the file is a 3000 px picture and returns its name."""
    with page.expect_download() as download:
        page.get_by_role("button", name="Download PNG").click()
    data = Path(download.value.path()).read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    assert max(int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")) == 3000
    return download.value.suggested_filename


def test_png_download_of_an_empty_plan_and_on_a_phone(servers, browser):
    context = browser.new_context(viewport={"width": 360, "height": 740})
    page = context.new_page()
    errors, downloads = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("download", lambda download: downloads.append(download))
    page.goto(f"{SITE}/about.html")

    def open_draft(walls: str):
        page.evaluate("""async (walls) => {
            const P = await import('/js/plan.js'), S = await import('/js/store.js');
            const plan = walls === 'none' ? P.emptyPlan() : P.fromRooms([{ name: 'חדר 😀 <b>', type: 'living', width: 500, length: 400 }]);
            S.save(S.KEYS.draft, { name: '', property_type: 'new_build', studio: { id: 's', name: 'Studio', slug: 's' }, plan });
        }""", walls)
        page.goto(f"{SITE}/editor.html")
        page.locator("#export-png").wait_for()
        page.locator("#tools button").first.wait_for()

    open_draft("none")
    page.get_by_role("button", name="Download PNG").click()
    page.get_by_text("There is nothing to download yet").wait_for()
    assert not downloads

    open_draft("one room")
    box = page.get_by_role("button", name="Download PNG").bounding_box()
    assert box["x"] >= 0 and box["x"] + box["width"] <= 360 and not overflows(page)
    assert downloaded_png(page) == "floor-plan-unsaved-draft.png"
    assert not errors
    context.close()


def test_guest_builds_plan_registers_and_saves(servers, page, api, make_user):
    designer = make_user("e2e-designer")
    studio = api.post("/v1/studios", json={"name": "E2E Studio"}, headers=designer.headers).json()["data"]
    client_email = unique_email("e2e-client")
    walls = page.locator("#canvas [data-kind=walls]")
    furniture = page.locator("#canvas [data-kind=furniture]")

    # Guest arrives through the studio link and sees the studio's name.
    page.goto(f"{SITE}/entry.html?studio={studio['slug']}")
    page.get_by_role("heading", name="Plan your home with E2E Studio.").wait_for()
    assert page.locator("#entry-kind").inner_text() == "Studio link"
    page.get_by_role("link", name="Start designing").click()

    # Wizard: two default rooms -> eight walls on the canvas.
    page.get_by_label("Project name").fill("E2E Flat")
    page.get_by_role("button", name="Generate 2D canvas").click()
    page.wait_for_url("**/editor.html")
    walls.first.wait_for(state="attached")
    assert walls.count() == 8

    # Place a sofa in the middle of the canvas.
    box = page.locator("#canvas").bounding_box()
    page.keyboard.press("f")
    page.locator("#catalog button[data-type=sofa]").click()
    page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    assert furniture.count() == 1
    # The same can be done without a pointer: choose from the catalog and press Enter to place it.
    page.keyboard.press("f")
    page.locator("#catalog button[data-type=chair]").press("Enter")
    page.keyboard.press("Enter")
    assert furniture.count() == 2

    # The 3D walkthrough walks the draft: the outer wall stops the walker, and W does not reach the wall tool.
    page.get_by_role("button", name="3D walkthrough").click()
    page.locator("#walk canvas[data-position]").wait_for()
    page.keyboard.down("w")
    stopped = page.locator("#walk canvas[data-position$=',30']")  # an attribute wait: the page's CSP forbids eval
    stopped.wait_for()
    page.wait_for_timeout(500)
    page.keyboard.up("w")
    assert stopped.count() == 1
    # Saving still works here: a guest is asked for an account.
    page.keyboard.press("Control+s")
    page.get_by_role("heading", name="Create an account to save your plan").wait_for()
    page.get_by_role("button", name="Not now").click()
    page.keyboard.press("Escape")
    page.locator("#walk").wait_for(state="hidden")
    assert page.locator("#tool-name").inner_text() == "Select and move"
    assert (walls.count(), furniture.count()) == (8, 2)

    # Scenario 1: a guest cannot persist; saving asks for an account.
    page.locator("#save").click()
    page.get_by_role("heading", name="Create an account to save your plan").wait_for()
    page.get_by_role("link", name="Create account").click()
    page.get_by_label("Email").fill(client_email)
    page.get_by_label("Password").fill("e2e-Password-123")
    page.get_by_role("button", name="Create account").click()

    # Back in the editor with the draft intact; the save dialog opens by itself.
    page.get_by_label("Version note (optional)").fill("first draft")
    page.keyboard.press("Enter")  # Enter in the note field saves (it must not act as Cancel)
    page.wait_for_url("**/editor.html?project=*")
    walls.first.wait_for(state="attached")
    page.get_by_text("Saved · v1").wait_for()
    assert (walls.count(), furniture.count()) == (8, 2)
    assert downloaded_png(page) == "e2e-flat-v1.png"

    # Scenario 2: move the sofa, save again, reload -> geometry and history are preserved.
    furniture.first.focus()
    page.keyboard.press("ArrowRight")
    page.get_by_text("Unsaved changes").wait_for()
    # The picture shows what is on screen, so an unsaved change is not labelled as a saved version.
    for _ in range(3):
        page.locator("#zoom-in").click()
    assert downloaded_png(page) == "e2e-flat-unsaved-draft.png"
    assert downloaded_png(page) == "e2e-flat-unsaved-draft.png"  # a second download works too
    page.locator("#save").click()
    page.get_by_role("button", name="Save version").click()
    page.get_by_text("Saved · v2").wait_for()
    # Dismissing the dialog with Escape must not save again.
    page.keyboard.press("Control+s")
    page.get_by_role("heading", name="Save a new version").wait_for()
    page.keyboard.press("Escape")
    page.get_by_role("heading", name="Save a new version").wait_for(state="hidden")
    # Selecting something without moving it is not a change.
    furniture.first.focus()
    page.wait_for_timeout(500)
    assert page.locator("#status-save").inner_text() == "Saved · v2"
    page.reload()
    walls.first.wait_for(state="attached")
    assert (walls.count(), furniture.count()) == (8, 2)
    assert page.locator(".version").count() == 2

    # Scenario 6: the studio's designer sees the client's project and its latest plan.
    project_id = page.url.split("project=")[1]
    seen = api.get(f"/v1/projects/{project_id}", headers=designer.headers).json()["data"]
    assert (seen["name"], seen["client_email"], seen["my_role"]) == ("E2E Flat", client_email, "designer")
    versions = api.get(f"/v1/projects/{project_id}/versions", headers=designer.headers).json()["data"]
    assert [(v["version_no"], v["author_role"], v["label"]) for v in versions] == [(2, "client", ""), (1, "client", "first draft")]
    first = api.get(f"/v1/projects/{project_id}/versions/{versions[1]['id']}", headers=designer.headers).json()["data"]["geometry"]
    latest = api.get(f"/v1/projects/{project_id}/versions/latest", headers=designer.headers).json()["data"]["geometry"]
    assert latest["furniture"][0]["x"] == first["furniture"][0]["x"] + 10
    assert latest["walls"] == first["walls"]


def test_designer_opens_studio_invites_and_revises_client_plan(servers, page, api, make_user):
    from tests.test_geometry import VALID

    # A new designer signs up through the UI and gets a studio with its own link.
    page.goto(f"{SITE}/auth.html?mode=signup&role=studio")
    page.get_by_label("Studio name").fill("Atelier E2E")
    page.get_by_label("Email").fill(unique_email("e2e-owner"))
    page.get_by_label("Password").fill("e2e-Password-123")
    page.get_by_role("button", name="Create account").click()
    page.wait_for_url("**/studio.html")
    page.get_by_role("heading", name="Atelier E2E").wait_for()
    studio_url = page.get_by_label("Studio link").input_value()
    slug = studio_url.split("studio=")[1]
    assert studio_url.startswith(f"{SITE}/entry.html?studio=atelier-e2e-")
    # A new studio has nothing yet: every metric is zero and the directory shows its empty state.
    assert [metric(page, name) for name in ("projects", "clients", "pending-invites", "new-this-month")] == ["0"] * 4
    page.get_by_text("No projects yet").wait_for()

    # Personal invite: appears as pending, and its link resolves publicly to this studio.
    page.get_by_label("Client name").fill("Dana Client")
    page.get_by_label("Client email").fill("dana@example.com")
    page.get_by_role("button", name="Create invite link").click()
    page.get_by_role("cell", name="Pending").wait_for()
    assert metric(page, "pending-invites") == "1"

    # A client of this studio saves a plan (through the API, as the editor would).
    client = make_user("e2e-invited")
    studio = api.get(f"/v1/studios/by-slug/{slug}").json()["data"]
    project = api.post(
        "/v1/projects", json={"studio_id": studio["id"], "name": "Dana's flat", "property_type": "new_build"}, headers=client.headers
    ).json()["data"]
    assert api.post(f"/v1/projects/{project['id']}/versions", json={"geometry": VALID}, headers=client.headers).status_code == 201

    # The designer finds it on the dashboard, opens it, revises it and saves a designer version.
    # A second project that was created but never saved has no plan to draw.
    unsaved = "Penthouse" + "W" * 50
    api.post("/v1/projects", json={"studio_id": studio["id"], "name": unsaved, "property_type": "existing"}, headers=client.headers)

    page.reload()
    card = page.get_by_role("article", name="Dana's flat")
    card.get_by_text(client.email).wait_for()
    card.scroll_into_view_if_needed()  # a plan preview is fetched when its card comes into view
    card.locator("svg.thumb").wait_for(state="attached")
    page.get_by_role("article", name=unsaved).locator(".thumb.empty").wait_for(state="attached")
    assert [metric(page, name) for name in ("projects", "clients", "new-this-month")] == ["2", "1", "2"]
    page.locator("#activity li").filter(has_text="Dana's flat").first.wait_for()

    # The search box narrows the directory in the browser.
    search = page.get_by_label("Search projects")
    search.fill("no such project")
    page.get_by_text("No projects match").wait_for()
    assert card.is_hidden()
    search.fill("dana")
    card.wait_for()
    assert page.get_by_role("article", name=unsaved).is_hidden()
    search.fill("")

    # A long unbroken project name must not push the page sideways on a phone.
    page.set_viewport_size({"width": 390, "height": 800})
    assert not overflows(page)
    page.set_viewport_size({"width": 1280, "height": 720})

    card.get_by_role("link", name="Launch 2D canvas").click()
    page.get_by_text("Editing as designer").wait_for()
    page.locator("#canvas [data-kind=furniture]").first.focus()
    page.keyboard.press("r")
    page.locator("#save").click()
    page.get_by_label("Version note (optional)").fill("rotated the sofa")
    page.get_by_role("button", name="Save version").click()
    page.get_by_text("Saved · v2").wait_for()
    page.get_by_text("v2 · designer").wait_for()

    # The client sees the designer's revision, labelled as such, and the original is untouched.
    versions = api.get(f"/v1/projects/{project['id']}/versions", headers=client.headers).json()["data"]
    assert [(v["version_no"], v["author_role"]) for v in versions] == [(2, "designer"), (1, "client")]
    latest = api.get(f"/v1/projects/{project['id']}/versions/latest", headers=client.headers).json()["data"]["geometry"]
    assert latest["furniture"][0]["rotation"] == 90

    # The dashboard's activity feed records the designer's save.
    page.goto(f"{SITE}/studio.html")
    page.locator("#activity li").filter(has_text="designer").first.wait_for()


def test_client_portal_entry_points(servers, page, api, make_user):
    designer = make_user("e2e-portal")
    # Markup in a studio name is shown as text, and a long unbroken word must not widen the page.
    name = ("<i>Studio</i> " + "Supercalifragilistic" * 4)[:80]
    studio = api.post("/v1/studios", json={"name": name}, headers=designer.headers).json()["data"]
    invite = api.post(
        f"/v1/studios/{studio['id']}/invites",
        json={"client_name": "Noa Levi", "client_email": "noa@example.com"},
        headers=designer.headers,
    ).json()["data"]

    # A personal invite greets the client by name.
    page.goto(f"{SITE}/entry.html?invite={invite['token']}")
    page.get_by_role("heading", name=f"Hi Noa Levi, plan your home with {name}.").wait_for()
    assert page.locator("#entry-kind").inner_text() == "Personal invitation"
    assert page.locator("h1 i").count() == 0
    page.set_viewport_size({"width": 390, "height": 800})
    assert not overflows(page)
    page.set_viewport_size({"width": 1280, "height": 720})

    # Skipping the wizard opens the editor on an empty plan.
    page.get_by_role("button", name="Open a blank canvas").click()
    page.wait_for_url("**/editor.html")
    page.locator("#canvas").wait_for()
    assert page.locator("#canvas [data-kind=walls]").count() == 0

    # With a draft in the browser, a blank canvas asks before replacing it. Declining keeps the draft.
    page.goto(f"{SITE}/entry.html?invite={invite['token']}")
    page.get_by_text("You have an unsaved plan in this browser").wait_for()
    page.get_by_role("button", name="Open a blank canvas").click()  # Playwright dismisses the confirm by default
    page.wait_for_timeout(300)
    assert "entry.html" in page.url
    page.once("dialog", lambda dialog: dialog.accept())
    page.get_by_role("button", name="Open a blank canvas").click()
    page.wait_for_url("**/editor.html")

    # Unknown, malformed and missing links all end on the same message, never on an error.
    for query in ("?studio=no-such-studio-000000", "?invite=short", "?invite=" + "x" * 32, ""):
        page.goto(f"{SITE}/entry.html{query}")
        page.get_by_role("heading", name="This link is not valid").wait_for()
        assert page.get_by_role("link", name="Start designing").count() == 0


def test_phone_layout_and_touch(servers, browser, api, make_user):
    designer = make_user("e2e-phone")
    studio = api.post("/v1/studios", json={"name": "Phone Studio"}, headers=designer.headers).json()["data"]
    context = browser.new_context(viewport={"width": 360, "height": 740}, has_touch=True, is_mobile=True)
    page = context.new_page()
    page.goto(f"{SITE}/entry.html?studio={studio['slug']}")
    assert not overflows(page)
    page.get_by_role("link", name="Start designing").tap()
    page.get_by_label("Project name").fill("Phone Flat")
    assert not overflows(page)
    page.get_by_role("button", name="Generate 2D canvas").tap()
    page.wait_for_url("**/editor.html")
    page.locator("#canvas [data-kind=walls]").first.wait_for(state="attached")
    assert not overflows(page)
    assert page.get_by_role("button", name="Sign in").is_visible()
    redo = page.get_by_role("button", name="Redo").bounding_box()
    assert redo["x"] + redo["width"] <= 360  # every tool fits

    def walkthrough_opens(width):
        button = page.get_by_role("button", name="3D walkthrough")
        edges = button.bounding_box()
        assert edges and edges["x"] >= 0 and edges["x"] + edges["width"] <= width
        button.tap()
        page.locator("#walk canvas[data-position]").wait_for()
        page.get_by_role("button", name="Back to 2D plan").tap()
        page.locator("#walk").wait_for(state="hidden")

    walkthrough_opens(360)

    furniture = page.locator("#canvas [data-kind=furniture]")
    canvas = page.locator("#canvas")
    box = canvas.bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    session = context.new_cdp_session(page)

    def touch(kind, *points):
        session.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": px, "y": py, "id": i} for i, (px, py) in enumerate(points)]})

    page.locator("[data-tool=furniture]").tap()
    page.locator("#catalog button[data-type=sofa]").tap()

    # A two-finger gesture with a placement tool moves the view and places nothing.
    before = canvas.get_attribute("viewBox")
    touch("touchStart", (x - 30, y))
    touch("touchStart", (x - 30, y), (x + 30, y))
    for step in range(1, 6):
        touch("touchMove", (x - 30 + step * 10, y), (x + 30 + step * 10, y))
    touch("touchEnd")
    assert furniture.count() == 0
    assert canvas.get_attribute("viewBox") != before

    # A cancelled touch places nothing; a tap places exactly one item.
    touch("touchStart", (x, y))
    touch("touchCancel")
    assert furniture.count() == 0
    page.touchscreen.tap(x, y)
    furniture.first.wait_for(state="attached")
    assert furniture.count() == 1

    # Held sideways, the canvas stays on screen.
    page.set_viewport_size({"width": 740, "height": 360})
    box = canvas.bounding_box()
    assert box["height"] > 150 and box["y"] + box["height"] <= 360
    walkthrough_opens(740)
    button, zoom = page.locator("#walk-open").bounding_box(), page.locator("#zoom").bounding_box()
    assert button["x"] + button["width"] <= zoom["x"]  # floating over the canvas, clear of the zoom buttons

    # A saved project has four tabs: sideways, they must not push the home link or sign out off the screen.
    client = make_user("e2e-phone-client")
    project = api.post(
        "/v1/projects", json={"studio_id": studio["id"], "name": "Phone Project", "property_type": "existing"}, headers=client.headers
    ).json()["data"]
    page.set_viewport_size({"width": 844, "height": 390})
    page.goto(f"{SITE}/auth.html?next=editor.html%3Fproject%3D{project['id']}")
    page.get_by_label("Email").fill(client.email)
    page.get_by_label("Password").fill(client.password)
    page.get_by_role("button", name="Sign in").tap()
    page.get_by_text("Editing as client").wait_for(state="attached")
    assert page.evaluate("window.innerWidth") == 844 and not overflows(page)
    for control in (page.locator("#home-link"), page.get_by_role("button", name="Sign out")):
        box = control.bounding_box()
        assert box["width"] > 0 and box["x"] >= 0 and box["x"] + box["width"] <= 844
    context.close()


PUBLIC_PAGES = ["index", "portfolio", "specialties", "specialties-designers", "specialties-clients", "specialties-plans",
                "specialties-versions", "about", "contact", "plan-apartment", "plan-living-room", "plan-home-office", "plan-kitchen"]


def test_public_pages_menu_and_entry_paths(servers, browser):
    context = browser.new_context(viewport={"width": 360, "height": 740})
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    # Every public page fits the narrowest phone and a phone held sideways, and its local files and links exist.
    for name in PUBLIC_PAGES:
        for width, height in ((360, 740), (844, 390)):
            page.set_viewport_size({"width": width, "height": height})
            page.goto(f"{SITE}/{name}.html")
            assert not overflows(page), (name, width)
        assert page.locator("h1").count() == 1, name
        assert page.locator("body > header, body > footer").count() == 2, name
        # The hover effect's second copy of a label is hidden from screen readers.
        assert page.locator(".button-text-bottom:not([aria-hidden]), .number-bottom:not([aria-hidden])").count() == 0, name
        local = page.evaluate("[...document.querySelectorAll('img[src], a[href], link[href], script[src]')]"
                              ".map(e => e.src || e.href).filter(u => u.startsWith(location.origin))")
        for url in set(local):
            assert page.request.get(url).ok, (name, url)
    assert not errors

    # The menu works from the keyboard and gives focus back.
    page.goto(f"{SITE}/index.html")
    button = page.get_by_role("button", name="Menu")
    button.focus()
    page.keyboard.press("Enter")
    page.get_by_role("link", name="Portfolio").first.wait_for()
    assert button.get_attribute("aria-expanded") == "true"
    page.keyboard.press("Escape")
    assert button.get_attribute("aria-expanded") == "false" and page.locator("#site-menu").is_hidden()
    assert button.evaluate("node => node === document.activeElement")

    # The moving line stops on a tap and restarts on the next one.
    strip = page.locator(".looping-strip-wrap")
    strip.click()
    assert page.locator(".looping-strip").first.evaluate("node => getComputedStyle(node).animationPlayState") == "paused"

    # A point on the room photo explains itself.
    page.get_by_role("button", name="Throw").click()
    assert page.locator("#note-title").inner_text() == "Throw"

    # The two entry paths of the app are on the home page.
    page.locator(".sh").get_by_role("link", name="Create a studio").click()
    page.get_by_role("heading", name="Create your studio").wait_for()
    page.goto(f"{SITE}/index.html")
    page.locator(".sh").get_by_role("link", name="Sign in to my projects").click()
    page.get_by_role("heading", name="Sign in").wait_for()
    context.close()


def test_public_pages_show_content_without_motion(servers, browser):
    context = browser.new_context(reduced_motion="reduce")
    page = context.new_page()
    page.goto(f"{SITE}/index.html")
    assert page.locator(".reveal").count() == 0
    assert page.locator(".site-loader").is_hidden()
    assert page.locator(".sh h1").evaluate("node => getComputedStyle(node).opacity") == "1"
    context.close()
