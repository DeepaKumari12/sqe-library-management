"""Serves the LibraryHub front-end on top of the Lab 12 REST API.

One Flask app answers both the HTML page (GET /) and the JSON API
(/books, /members/<id>/borrow ...), so the page's fetch() calls are
same-origin and need no CORS setup.

Run it with::

    python src/webapp/app.py            # http://127.0.0.1:5000

Optional environment variable ``BORROW_DELAY`` (seconds) adds artificial
latency to POST /members/<id>/borrow -- used by the Task 3 experiment.
"""
import os
import sys

from flask import Blueprint, render_template

# Allow ``python src/webapp/app.py`` to find the sibling ``api`` package.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from api.app import create_app  # noqa: E402

ui = Blueprint("ui", __name__, template_folder="templates")


@ui.get("/")
def index():
    return render_template("index.html")


def create_web_app(borrow_delay=None):
    """Build the API app and mount the HTML page on it."""
    if borrow_delay is None:
        borrow_delay = float(os.environ.get("BORROW_DELAY", "0"))
    app = create_app(borrow_delay=borrow_delay)
    app.register_blueprint(ui)
    return app


if __name__ == "__main__":
    create_web_app().run(debug=os.environ.get("FLASK_DEBUG") == "1", port=5000)
