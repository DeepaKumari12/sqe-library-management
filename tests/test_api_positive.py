"""Task 3 - positive-path tests for every endpoint.

Each test asserts all three layers: (1) status code, (2) response schema,
(3) response content.
"""

ISBN = "9780132350884"


def test_post_books_creates_book(client):
    resp = client.post("/books", json={
        "title": "Clean Code", "isbn": ISBN,
        "author": "R. Martin", "total_copies": 3})
    # layer 1: status
    assert resp.status_code == 201
    assert resp.content_type == "application/json"
    body = resp.get_json()
    # layer 2: schema
    assert set(body) == {"title", "isbn", "author", "available_copies"}
    assert isinstance(body["available_copies"], int)
    # layer 3: content
    assert body == {"title": "Clean Code", "isbn": ISBN,
                    "author": "R. Martin", "available_copies": 3}


def test_get_book_returns_existing_book(client, add_book):
    add_book(copies=2)
    resp = client.get(f"/books/{ISBN}")
    assert resp.status_code == 200
    body = resp.get_json()
    assert set(body) == {"title", "isbn", "author", "available_copies"}
    assert body == {"title": "Clean Code", "isbn": ISBN,
                    "author": "R. Martin", "available_copies": 2}


def test_borrow_decrements_available_copies(client, add_book):
    add_book(copies=2)
    resp = client.post("/members/501/borrow", json={"isbn": ISBN})
    assert resp.status_code == 200
    body = resp.get_json()
    assert set(body) == {"isbn", "available_copies"}
    assert body == {"isbn": ISBN, "available_copies": 1}
    # the change is visible through the book endpoint too
    assert client.get(f"/books/{ISBN}").get_json()["available_copies"] == 1


def test_return_increments_available_copies(client, add_book):
    add_book(copies=1)
    client.post("/members/501/borrow", json={"isbn": ISBN})
    resp = client.post("/members/501/return", json={"isbn": ISBN})
    assert resp.status_code == 200
    body = resp.get_json()
    assert set(body) == {"isbn", "available_copies"}
    assert body == {"isbn": ISBN, "available_copies": 1}


def test_fines_zero_for_on_time_return(client, add_book):
    add_book()
    client.post("/members/501/borrow", json={"isbn": ISBN})
    client.post("/members/501/return", json={"isbn": ISBN})
    resp = client.get("/members/501/fines")
    assert resp.status_code == 200
    body = resp.get_json()
    assert set(body) == {"member_id", "total_fine", "tier"}
    assert body == {"member_id": "501", "total_fine": 0, "tier": "None"}


def test_fines_for_late_return(client, add_book):
    add_book()
    client.post("/members/501/borrow", json={"isbn": ISBN})
    client.post("/members/501/return", json={"isbn": ISBN, "days_overdue": 10})
    resp = client.get("/members/501/fines")
    assert resp.status_code == 200
    # 10 days x 10 per day = 100; 10 days falls in the 'Medium' tier (8-14)
    assert resp.get_json() == {"member_id": "501", "total_fine": 100,
                               "tier": "Medium"}


def test_get_books_lists_all_books(client, add_book):
    add_book(isbn="9780132350884", title="Clean Code")
    add_book(isbn="9780134757599", title="Refactoring", author="M. Fowler")
    resp = client.get("/books")
    assert resp.status_code == 200
    body = resp.get_json()
    assert isinstance(body, list) and len(body) == 2
    assert {b["isbn"] for b in body} == {"9780132350884", "9780134757599"}
    assert {b["title"] for b in body} == {"Clean Code", "Refactoring"}


def test_get_books_empty_catalog(client):
    resp = client.get("/books")
    assert resp.status_code == 200
    assert resp.get_json() == []