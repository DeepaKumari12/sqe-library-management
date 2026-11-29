"""LibraryHub REST API (Lab 12).

A thin Flask wrapper around the existing ``library`` package so the
library logic can be tested at the HTTP boundary.

Endpoints
---------
POST /books                  add a book to the catalog          -> 201
GET  /books                  list every book in the catalog     -> 200
GET  /books/<isbn>           fetch one book                     -> 200 / 404
POST /members/<id>/borrow    borrow a book by ISBN              -> 200 / 400 / 404
POST /members/<id>/return    return a borrowed book             -> 200 / 400 / 404
GET  /members/<id>/fines     fines owed by a member             -> 200 / 404

Error responses always have the JSON shape ``{"error": "<message>"}``.

Lab 13 note: ``create_app(borrow_delay=<seconds>)`` makes POST
/members/<id>/borrow sleep before answering. It simulates network latency
for the explicit-wait experiment and defaults to 0 (no delay).
"""
import os
import time

from flask import Flask, jsonify, request

from library.book import Book
from library.library import Library, fine_tier, validate_isbn

FINE_PER_DAY = 10  # currency units charged per overdue day


def _error(message, status):
    return jsonify({"error": message}), status


def _is_int(value):
    """True for real integers only (bool is a subclass of int in Python)."""
    return isinstance(value, int) and not isinstance(value, bool)


def _book_json(book):
    # Public contract: exactly these four keys -- no internal fields leak.
    return {
        "title": book.title,
        "isbn": book.item_id,
        "author": book.author,
        "available_copies": book.available_copies,
    }


def create_app(borrow_delay=0.0):
    # CSRF protection is intentionally not enabled (python:S4502): this is a stateless
    # JSON API with no cookies or sessions, so a cross-site request has no ambient
    # credential to ride on.
    app = Flask(__name__)  # NOSONAR
    library = Library()
    loans = {}   # member_id -> list of ISBNs currently on loan
    fines = {}   # member_id -> list of days_overdue values (one per late return)

    def json_body():
        body = request.get_json(silent=True)
        return body if isinstance(body, dict) else None

    # ---------------------------------------------------------------- books
    @app.post("/books")
    def add_book():
        body = json_body()
        if body is None:
            return _error("Request body must be a JSON object.", 400)

        title = body.get("title")
        if "title" not in body:
            return _error("Missing required field: 'title'.", 400)
        if not isinstance(title, str) or not title.strip():
            return _error("'title' must be a non-empty string.", 400)

        if "isbn" not in body:
            return _error("Missing required field: 'isbn'.", 400)
        isbn = body["isbn"]
        if not validate_isbn(isbn):
            return _error("'isbn' must be exactly 13 numeric digits.", 400)

        author = body.get("author")
        if author is not None and not isinstance(author, str):
            return _error("'author' must be a string.", 400)

        copies = body.get("total_copies", 1)
        if not _is_int(copies) or copies < 1:
            return _error("'total_copies' must be an integer >= 1.", 400)

        if isbn in library.catalog:
            return _error("A book with ISBN '" + isbn + "' already exists.", 409)

        book = Book(title, isbn, author, copies)
        library.add_book(book)
        return jsonify(_book_json(book)), 201

    @app.get("/books")
    def list_books():
        return jsonify([_book_json(b) for b in library.catalog.values()]), 200

    @app.get("/books/<isbn>")
    def get_book(isbn):
        book = library.catalog.get(isbn)
        if book is None:
            return _error("Book with ISBN '" + isbn + "' not found.", 404)
        return jsonify(_book_json(book)), 200

    # -------------------------------------------------------------- members
    def read_isbn():
        """Return (isbn, error_response). Exactly one of them is None."""
        body = json_body()
        if body is None:
            return None, _error("Request body must be a JSON object.", 400)
        if "isbn" not in body:
            return None, _error("Missing required field: 'isbn'.", 400)
        if not isinstance(body["isbn"], str):
            return None, _error("'isbn' must be a string.", 400)
        return body["isbn"], None

    @app.post("/members/<member_id>/borrow")
    def borrow(member_id):
        if borrow_delay:
            time.sleep(borrow_delay)  # simulated network latency (Lab 13)
        isbn, err = read_isbn()
        if err:
            return err
        book = library.catalog.get(isbn)
        if book is None:
            return _error("Book with ISBN '" + isbn + "' not found.", 404)
        if book.available_copies <= 0:
            return _error("No copies of '" + book.title + "' are available.", 400)
        try:
            library.borrow_book(member_id, isbn)  # enforces the 5-book limit
        except ValueError as exc:
            return _error(str(exc), 400)
        book.available_copies -= 1
        loans.setdefault(member_id, []).append(isbn)
        return jsonify({"isbn": isbn, "available_copies": book.available_copies}), 200

    @app.post("/members/<member_id>/return")
    def return_book(member_id):
        isbn, err = read_isbn()
        if err:
            return err
        if member_id not in loans:
            return _error("Member '" + member_id + "' not found.", 404)
        book = library.catalog.get(isbn)
        if book is None:
            return _error("Book with ISBN '" + isbn + "' not found.", 404)
        if isbn not in loans[member_id]:
            return _error("Member '" + member_id + "' has not borrowed this book.", 400)

        days_overdue = request.get_json(silent=True).get("days_overdue", 0)
        if not _is_int(days_overdue) or days_overdue < 0:
            return _error("'days_overdue' must be a non-negative integer.", 400)

        loans[member_id].remove(isbn)
        library.member_loans[member_id] -= 1
        book.available_copies = min(book.available_copies + 1, book.total_copies)
        if days_overdue > 0:
            fines.setdefault(member_id, []).append(days_overdue)
        return jsonify({"isbn": isbn, "available_copies": book.available_copies}), 200

    @app.get("/members/<member_id>/fines")
    def get_fines(member_id):
        if member_id not in loans:
            return _error("Member '" + member_id + "' not found.", 404)
        late = fines.get(member_id, [])
        return jsonify({
            "member_id": member_id,
            "total_fine": sum(late) * FINE_PER_DAY,
            "tier": fine_tier(max(late, default=0)),
        }), 200

    return app


if __name__ == "__main__":
    create_app().run(debug=os.environ.get("FLASK_DEBUG") == "1")