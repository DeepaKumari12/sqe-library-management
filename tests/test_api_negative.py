"""Task 4 - negative and boundary tests (Labs 5-6 thinking applied to the API)."""
import pytest

ISBN = "9780132350884"


# ---- the four tests required by the handout ---------------------------------

def test_get_unknown_isbn_returns_404(client):
    resp = client.get("/books/0000000000000")
    assert resp.status_code == 404
    assert "not found" in resp.get_json()["error"].lower()


def test_borrow_with_zero_copies_returns_400(client, add_book):
    add_book(copies=1)
    assert client.post("/members/501/borrow", json={"isbn": ISBN}).status_code == 200
    resp = client.post("/members/502/borrow", json={"isbn": ISBN})
    assert resp.status_code == 400
    assert "available" in resp.get_json()["error"].lower()


def test_post_books_missing_title_returns_400_with_error_message(client):
    resp = client.post("/books", json={"isbn": ISBN, "author": "R. Martin"})
    assert resp.status_code == 400
    body = resp.get_json()
    assert "error" in body
    assert "title" in body["error"]          # descriptive: names the bad field


def test_sixth_borrow_returns_400_at_five_book_limit(client, add_book):
    add_book(copies=10)
    for _ in range(5):                        # 5 loans are allowed ...
        assert client.post("/members/501/borrow",
                           json={"isbn": ISBN}).status_code == 200
    resp = client.post("/members/501/borrow", json={"isbn": ISBN})
    assert resp.status_code == 400            # ... the 6th is rejected
    assert "maximum" in resp.get_json()["error"].lower()
    # a rejected borrow must not consume a copy
    assert client.get(f"/books/{ISBN}").get_json()["available_copies"] == 5


# ---- boundary: the 5-book limit (BVA: 4 ok, 5 ok, 6 rejected) ----------------

def test_fifth_borrow_is_still_allowed(client, add_book):
    add_book(copies=10)
    for _ in range(4):
        client.post("/members/501/borrow", json={"isbn": ISBN})
    resp = client.post("/members/501/borrow", json={"isbn": ISBN})
    assert resp.status_code == 200
    assert resp.get_json()["available_copies"] == 5


def test_limit_is_per_member(client, add_book):
    add_book(copies=10)
    for _ in range(5):
        client.post("/members/501/borrow", json={"isbn": ISBN})
    # a different member is unaffected by member 501's limit
    assert client.post("/members/502/borrow", json={"isbn": ISBN}).status_code == 200


def test_return_frees_a_slot_under_the_limit(client, add_book):
    add_book(copies=10)
    for _ in range(5):
        client.post("/members/501/borrow", json={"isbn": ISBN})
    client.post("/members/501/return", json={"isbn": ISBN})
    assert client.post("/members/501/borrow", json={"isbn": ISBN}).status_code == 200


# ---- boundary: total_copies and days_overdue ---------------------------------

@pytest.mark.parametrize("copies, expected", [
    (0, 400), (-1, 400), (1, 201), (2, 201),
], ids=["zero", "negative", "min_valid", "above_min"])
def test_total_copies_boundary(client, copies, expected):
    resp = client.post("/books", json={"title": "T", "isbn": ISBN,
                                       "total_copies": copies})
    assert resp.status_code == expected


@pytest.mark.parametrize("days, expected_status", [
    (-1, 400), (0, 200), (1, 200), (7, 200), (8, 200),
], ids=["negative", "zero", "one", "seven", "eight"])
def test_days_overdue_boundary(client, add_book, days, expected_status):
    add_book()
    client.post("/members/501/borrow", json={"isbn": ISBN})
    resp = client.post("/members/501/return",
                       json={"isbn": ISBN, "days_overdue": days})
    assert resp.status_code == expected_status


@pytest.mark.parametrize("days, tier", [
    (0, "None"), (1, "Low"), (7, "Low"), (8, "Medium"),
    (14, "Medium"), (15, "High"), (30, "High"), (31, "Severe"),
])
def test_fine_tier_boundaries_through_the_api(client, add_book, days, tier):
    add_book()
    client.post("/members/501/borrow", json={"isbn": ISBN})
    client.post("/members/501/return", json={"isbn": ISBN, "days_overdue": days})
    body = client.get("/members/501/fines").get_json()
    assert body["tier"] == tier
    assert body["total_fine"] == days * 10


# ---- malformed / invalid input ----------------------------------------------

@pytest.mark.parametrize("payload, field", [
    ({"isbn": ISBN}, "title"),
    ({"title": "T"}, "isbn"),
    ({"title": "", "isbn": ISBN}, "title"),
    ({"title": 123, "isbn": ISBN}, "title"),
    ({"title": "T", "isbn": "123"}, "isbn"),
    ({"title": "T", "isbn": 9780132350884}, "isbn"),
    ({"title": "T", "isbn": ISBN, "total_copies": "two"}, "total_copies"),
    ({"title": "T", "isbn": ISBN, "total_copies": True}, "total_copies"),
    ({"title": "T", "isbn": ISBN, "author": 5}, "author"),
], ids=["no_title", "no_isbn", "empty_title", "title_wrong_type",
        "isbn_too_short", "isbn_not_string", "copies_wrong_type",
        "copies_bool", "author_wrong_type"])
def test_post_books_invalid_payloads(client, payload, field):
    resp = client.post("/books", json=payload)
    assert resp.status_code == 400
    assert field in resp.get_json()["error"]


@pytest.mark.parametrize("raw", ["not json at all", "[1, 2, 3]", ""],
                         ids=["garbage", "json_list", "empty_body"])
def test_post_books_non_object_body_returns_400(client, raw):
    resp = client.post("/books", data=raw, content_type="application/json")
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_duplicate_isbn_returns_409(client, add_book):
    assert add_book().status_code == 201
    resp = add_book()
    assert resp.status_code == 409
    assert "already exists" in resp.get_json()["error"]


def test_borrow_missing_isbn_field_returns_400(client):
    resp = client.post("/members/501/borrow", json={})
    assert resp.status_code == 400
    assert "isbn" in resp.get_json()["error"]


def test_borrow_isbn_wrong_type_returns_400(client):
    resp = client.post("/members/501/borrow", json={"isbn": 9780132350884})
    assert resp.status_code == 400


def test_borrow_unknown_isbn_returns_404(client):
    resp = client.post("/members/501/borrow", json={"isbn": "1111111111111"})
    assert resp.status_code == 404


def test_return_unknown_member_returns_404(client, add_book):
    add_book()
    resp = client.post("/members/999/return", json={"isbn": ISBN})
    assert resp.status_code == 404


def test_return_book_not_on_loan_returns_400(client, add_book):
    add_book()
    add_book(isbn="9780134757599", title="Refactoring")
    client.post("/members/501/borrow", json={"isbn": ISBN})
    resp = client.post("/members/501/return", json={"isbn": "9780134757599"})
    assert resp.status_code == 400


def test_return_wrong_type_days_overdue_returns_400(client, add_book):
    add_book()
    client.post("/members/501/borrow", json={"isbn": ISBN})
    resp = client.post("/members/501/return",
                       json={"isbn": ISBN, "days_overdue": "three"})
    assert resp.status_code == 400


def test_fines_unknown_member_returns_404(client):
    resp = client.get("/members/999/fines")
    assert resp.status_code == 404
    assert "error" in resp.get_json()


def test_returned_copies_never_exceed_total(client, add_book):
    add_book(copies=1)
    client.post("/members/501/borrow", json={"isbn": ISBN})
    client.post("/members/501/return", json={"isbn": ISBN})
    # a second return of the same loan is rejected, count stays at total
    assert client.post("/members/501/return",
                       json={"isbn": ISBN}).status_code == 400
    assert client.get(f"/books/{ISBN}").get_json()["available_copies"] == 1
