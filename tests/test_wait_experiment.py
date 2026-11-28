"""Lab 13, Task 3 -- explicit waits vs. fixed sleeps.

The server answers POST /members/<id>/borrow only after a 1-second delay
(simulated network latency). The same scenario -- borrow one copy and read
the available-copies count -- is checked with four waiting strategies.

This module is SKIPPED in normal runs because the "bad" variants are
*supposed* to fail. Run it on purpose with:

    RUN_WAIT_EXPERIMENT=1 python -m pytest tests/test_wait_experiment.py --headless

or let scripts/run_wait_experiment.py repeat it 5 times and print the table.
"""
import os
import time

import pytest

from pages.catalog_page import CatalogPage

pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_WAIT_EXPERIMENT") != "1",
    reason="Task 3 experiment: set RUN_WAIT_EXPERIMENT=1 to run it.")

ISBN = "9780132350884"
API_DELAY = 1.0   # seconds added to POST /members/<id>/borrow


@pytest.fixture
def slow_page(driver, start_server):
    page = CatalogPage(driver)
    page.open(start_server(borrow_delay=API_DELAY))
    page.add_book("Clean Code", ISBN, "R. Martin", 3)
    assert page.get_available_copies_display(ISBN) == 3   # adding is not delayed
    return page


def test_explicit_wait(slow_page):
    """WebDriverWait polls until the cell changes (or 5 s pass)."""
    slow_page.borrow(ISBN)
    assert slow_page.wait_for_available_copies(ISBN, 2) == 2


def test_no_wait(slow_page):
    """Reads the cell straight after the click -> still shows the old value."""
    slow_page.borrow(ISBN)
    assert slow_page.get_available_copies_display(ISBN) == 2


def test_sleep_too_short(slow_page):
    """A guessed sleep (0.2 s) is shorter than the 1 s latency."""
    slow_page.borrow(ISBN)
    time.sleep(0.2)
    assert slow_page.get_available_copies_display(ISBN) == 2


def test_sleep_equal_to_latency(slow_page):
    """A sleep that equals the latency is a coin-flip: it races the server."""
    slow_page.borrow(ISBN)
    time.sleep(1.0)
    assert slow_page.get_available_copies_display(ISBN) == 2
