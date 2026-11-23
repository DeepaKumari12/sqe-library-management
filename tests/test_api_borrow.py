"""Worked example from the Lab 12 handout."""


def test_borrow_book_when_available(client):
    client.post('/books', json={
        'title': 'Clean Code', 'isbn': '9780132350884',
        'author': 'R. Martin', 'total_copies': 1})
    resp = client.post('/members/501/borrow', json={'isbn': '9780132350884'})
    assert resp.status_code == 200
    assert resp.get_json() == {'isbn': '9780132350884', 'available_copies': 0}