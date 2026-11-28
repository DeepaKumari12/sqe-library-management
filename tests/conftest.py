import pytest

from library.library import Library


@pytest.fixture
def empty_library():
    """A brand-new, empty Library instance.

    scope='function' (the default): every test that requests this fixture
    gets its own fresh Library. borrow_book() mutates internal state
    (member_loans), so tests MUST NOT share an instance -- otherwise a
    loan registered in one test would still be counted in the next test,
    making tests order-dependent and non-repeatable. Function scope is the
    right choice whenever the fixture's state is cheap to build AND gets
    mutated by the test.
    """
    return Library()


@pytest.fixture(scope="module")
def isbn_pool():
    """A pool of 20 pre-generated, valid 13-digit ISBNs.

    scope='module': this data is read-only (no test ever mutates the
    list) and is treated as "expensive setup". Since nothing about it
    changes between tests, it is safe and faster to build it once per
    test module and hand every test in that module the same list.
    """
    return [f"97800000000{i:02d}" for i in range(20)]


# ---------------------------------------------------------------- Lab 12 (API)
from api.app import create_app  # noqa: E402


@pytest.fixture
def client():
    """Flask test client backed by a brand-new app (and empty Library).

    scope='function': the API keeps its catalog and loans in memory, so every
    test gets a fresh app -- no state leaks between tests.
    """
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture
def add_book(client):
    """Helper factory: add_book(isbn, title=..., copies=...) -> response."""
    def _add(isbn="9780132350884", title="Clean Code",
             author="R. Martin", copies=1):
        return client.post("/books", json={
            "title": title, "isbn": isbn,
            "author": author, "total_copies": copies})
    return _add

# ------------------------------------------------------------ Lab 13 (Selenium)
# Selenium / werkzeug are imported lazily inside the fixtures so the API and
# unit tests still run on a machine where selenium is not installed.
import os  # noqa: E402
import threading  # noqa: E402


def _build_driver(browser, headless):
    """Create a WebDriver. Selenium Manager downloads the driver binary."""
    if browser == "chrome":
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service

        options = Options()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1280,900")
        if os.environ.get("CI"):  # CI runners (Lab 14) need these flags
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
        if os.environ.get("BROWSER_BINARY"):
            options.binary_location = os.environ["BROWSER_BINARY"]
        service = Service(os.environ["DRIVER_PATH"]) if os.environ.get("DRIVER_PATH") else Service()
        return webdriver.Chrome(options=options, service=service)

    from selenium import webdriver
    from selenium.webdriver.firefox.options import Options
    from selenium.webdriver.firefox.service import Service

    options = Options()
    if headless:
        options.add_argument("-headless")
    options.add_argument("--width=1280")
    options.add_argument("--height=900")
    if os.environ.get("BROWSER_BINARY"):
        options.binary_location = os.environ["BROWSER_BINARY"]
    service = Service(os.environ["DRIVER_PATH"]) if os.environ.get("DRIVER_PATH") else Service()
    return webdriver.Firefox(options=options, service=service)


@pytest.fixture
def start_server():
    """Factory: start_server(borrow_delay=0) -> base URL of a fresh live app.

    Each call boots a brand-new app (empty catalog) on a free port in a
    background thread; every server is shut down at teardown.
    """
    from werkzeug.serving import make_server
    from webapp.app import create_web_app

    servers = []

    def _start(borrow_delay=0.0):
        app = create_web_app(borrow_delay=borrow_delay)
        server = make_server("127.0.0.1", 0, app, threaded=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        servers.append(server)
        return f"http://127.0.0.1:{server.server_port}"

    yield _start
    for server in servers:
        server.shutdown()


@pytest.fixture
def live_server(start_server):
    """Base URL of a fresh live server with no artificial latency."""
    return start_server()


@pytest.fixture
def driver(request):
    """A real browser, headed by default; --headless hides the window."""
    drv = _build_driver(request.config.getoption("--browser"),
                        request.config.getoption("--headless"))
    drv.implicitly_wait(0)  # explicit waits only -- never mix the two
    yield drv
    drv.quit()


@pytest.fixture
def catalog_page(driver, live_server):
    """A CatalogPage already opened on a fresh server."""
    from pages.catalog_page import CatalogPage

    page = CatalogPage(driver)
    page.open(live_server)
    return page
