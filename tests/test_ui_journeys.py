"""Lab 13 -- critical user journeys, driven through the CatalogPage object.

Run headed  : python -m pytest tests/test_ui_journeys.py
Run headless: python -m pytest tests/test_ui_journeys.py --headless
Other browser: add --browser firefox
"""
import requests

ISBN = "9780132350884"


def test_journey_1_add_book_appears_in_table(catalog_page):
    catalog_page.add_book("Clean Code", ISBN, "R. Martin", 3)

    row = catalog_page.book_row_text(ISBN)

    assert "Clean Code" in row
    assert ISBN in row
    assert "R. Martin" in row
    assert catalog_page.get_available_copies_display(ISBN) == 3
    assert catalog_page.row_count() == 1


def test_journey_2_borrow_decreases_available_copies(catalog_page):
    catalog_page.add_book("Clean Code", ISBN, "R. Martin", 3)
    assert catalog_page.get_available_copies_display(ISBN) == 3

    catalog_page.borrow(ISBN)
    assert catalog_page.wait_for_available_copies(ISBN, 2) == 2

    catalog_page.set_member("502")      # a different member borrows too
    catalog_page.borrow(ISBN)
    assert catalog_page.wait_for_available_copies(ISBN, 1) == 1


def test_journey_3_empty_title_shows_error_and_skips_api(
        catalog_page, live_server):
    catalog_page.install_fetch_spy()

    catalog_page.add_book("", ISBN, "R. Martin", 2)

    assert "title is required" in catalog_page.error_message().lower()
    assert catalog_page.api_calls() == []          # the UI never called the API
    assert catalog_page.row_count() == 0
    # ...and the server confirms nothing was created.
    assert requests.get(live_server + "/books", timeout=5).json() == []


def test_journey_4_cannot_borrow_when_no_copies_left(catalog_page):
    catalog_page.add_book("Clean Code", ISBN, "R. Martin", 1)

    catalog_page.borrow(ISBN)                      # takes the last copy
    assert catalog_page.wait_for_available_copies(ISBN, 0) == 0

    catalog_page.install_fetch_spy()
    catalog_page.borrow(ISBN)                      # must be blocked by the UI

    assert "no copies available" in catalog_page.error_message().lower()
    assert catalog_page.get_available_copies_display(ISBN) == 0
    assert catalog_page.api_calls() == []          # blocked before any API call
