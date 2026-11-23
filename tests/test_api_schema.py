"""Task 5 - schema / contract assertions."""

EXPECTED_KEYS = {"title", "isbn", "author", "available_copies"}


def test_get_books_full_schema(client, add_book):
    add_book(isbn="9780132350884", title="Clean Code", author="R. Martin", copies=2)
    add_book(isbn="9780134757599", title="Refactoring", author="M. Fowler", copies=1)

    resp = client.get("/books")

    assert resp.status_code == 200
    assert resp.content_type == "application/json"
    body = resp.get_json()
    assert isinstance(body, list) and len(body) == 2
    for book in body:
        # exactly these keys: a leaked internal field (status, borrower,
        # total_copies, item_id ...) makes this assertion fail
        assert set(book.keys()) == EXPECTED_KEYS
        assert isinstance(book["title"], str)
        assert isinstance(book["isbn"], str) and len(book["isbn"]) == 13
        assert isinstance(book["author"], str)
        assert isinstance(book["available_copies"], int)
        assert not isinstance(book["available_copies"], bool)
        assert book["available_copies"] >= 0