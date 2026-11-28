"""Page Object for the LibraryHub catalog page.

All locators and Selenium calls live here. Tests only call business-level
methods such as ``add_book()`` or ``borrow()``, so if the HTML changes only
this file has to be updated.

Waiting policy: nothing in this file uses ``time.sleep()``. Every method that
depends on the page reacting to an API call uses an explicit wait
(``WebDriverWait`` + ``expected_conditions``).
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class CatalogPage:
    DEFAULT_TIMEOUT = 5  # seconds

    # ------------------------------------------------------------ locators
    TITLE_INPUT = (By.ID, "title-input")
    ISBN_INPUT = (By.ID, "isbn-input")
    AUTHOR_INPUT = (By.ID, "author-input")
    COPIES_INPUT = (By.ID, "copies-input")
    ADD_BTN = (By.ID, "add-btn")
    MEMBER_INPUT = (By.ID, "member-input")
    ERROR_MSG = (By.ID, "error-msg")
    SUCCESS_MSG = (By.ID, "success-msg")

    def __init__(self, driver, timeout=DEFAULT_TIMEOUT):
        self.driver = driver
        self.timeout = timeout

    def _wait(self, timeout=None):
        return WebDriverWait(self.driver, timeout or self.timeout)

    # -------------------------------------------------------------- basics
    def open(self, url):
        self.driver.get(url)
        # The page is ready once the add-book form is clickable.
        self._wait().until(EC.element_to_be_clickable(self.ADD_BTN))

    # ------------------------------------------------------------- actions
    def _type(self, locator, value):
        field = self.driver.find_element(*locator)
        field.clear()
        field.send_keys(str(value))

    def add_book(self, title, isbn, author, copies):
        self._type(self.TITLE_INPUT, title)
        self._type(self.ISBN_INPUT, isbn)
        self._type(self.AUTHOR_INPUT, author)
        self._type(self.COPIES_INPUT, copies)
        self.driver.find_element(*self.ADD_BTN).click()

    def set_member(self, member_id):
        self._type(self.MEMBER_INPUT, member_id)

    def borrow(self, isbn):
        """Click the Borrow button on the row of ``isbn``."""
        button = self._wait().until(
            EC.element_to_be_clickable((By.ID, f"borrow-{isbn}")))
        button.click()

    # ------------------------------------------------------------- reading
    def book_row_text(self, isbn):
        """Text of the table row for ``isbn`` (waits for the row to appear)."""
        row = self._wait().until(
            EC.presence_of_element_located((By.ID, f"row-{isbn}")))
        return row.text

    def get_available_copies_display(self, isbn):
        """Available-copies count currently shown in the table, as an int.

        Reads the cell *immediately* (after the row exists). It does not wait
        for a pending API call -- use ``wait_for_available_copies`` for that.
        """
        self._wait().until(
            EC.presence_of_element_located((By.ID, f"row-{isbn}")))
        cell = self.driver.find_element(By.ID, f"avail-{isbn}")
        return int(cell.text)

    def wait_for_available_copies(self, isbn, expected, timeout=None):
        """Explicit wait until the available-copies cell shows ``expected``.

        Returns the displayed count. Raises ``TimeoutException`` if the page
        never reaches that value, which is exactly the failure we want to see.
        """
        locator = (By.ID, f"avail-{isbn}")
        self._wait(timeout).until(
            EC.text_to_be_present_in_element(locator, str(expected)))
        return self.get_available_copies_display(isbn)

    def error_message(self):
        """Text of the visible error banner (waits until it is shown)."""
        element = self._wait().until(
            EC.visibility_of_element_located(self.ERROR_MSG))
        return element.text

    def success_message(self):
        element = self._wait().until(
            EC.visibility_of_element_located(self.SUCCESS_MSG))
        return element.text

    def row_count(self):
        return len(self.driver.find_elements(By.CSS_SELECTOR, "#books-body tr"))

    # --------------------------------------------- "did the UI call the API?"
    def install_fetch_spy(self):
        """Wrap window.fetch so tests can see which API calls the page makes."""
        self.driver.execute_script(
            "window.__apiCalls = [];"
            "const original = window.fetch;"
            "window.fetch = function (url, options) {"
            "  window.__apiCalls.push((options && options.method || 'GET') + ' ' + url);"
            "  return original.apply(this, arguments);"
            "};"
        )

    def api_calls(self):
        """List of 'METHOD url' strings made since ``install_fetch_spy()``."""
        return self.driver.execute_script("return window.__apiCalls || [];")
