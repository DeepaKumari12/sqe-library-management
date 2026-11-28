import os
import sys

SRC_PATH = os.path.join(os.path.dirname(__file__), "src")
if SRC_PATH not in sys.path:
    sys.path.insert(0, SRC_PATH)


# ------------------------------------------------------------ Lab 13 (Selenium)
def pytest_addoption(parser):
    group = parser.getgroup("selenium", "Selenium UI tests (Lab 13)")
    group.addoption(
        "--headless", action="store_true",
        default=os.environ.get("HEADLESS", "").lower() in ("1", "true", "yes"),
        help="Run the browser without a visible window (also: HEADLESS=1).")
    group.addoption(
        "--browser", action="store", default=os.environ.get("BROWSER", "chrome"),
        choices=("chrome", "firefox"),
        help="Browser used by the UI tests (default: chrome).")
