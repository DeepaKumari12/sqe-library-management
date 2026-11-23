# API Exploration Notes — LibraryHub (Lab 12, Task 2)

Manual exploration performed **before** automating, using `curl` against the live Flask server.

**How the server was started** (from the repo root):

```bash
cd src
python -m api.app        # serves on http://127.0.0.1:5000
```

**Notes**

- Flask's `jsonify` sorts JSON keys alphabetically, so key order differs from the order in the code.
- Every error response has the shape `{"error": "<message>"}`.
- Cases 9–15 and 17–19 are *deliberately invalid* requests (missing field, wrong type, unknown id, etc.).

## Summary table

| # | Scenario | Method & Path | Status |
|---|---|---|---|
| 1 | Add book (valid) | `POST /books` | 201 |
| 2 | Add second book | `POST /books` | 201 |
| 3 | Get book | `GET /books/9780132350884` | 200 |
| 4 | List books | `GET /books` | 200 |
| 5 | Borrow (valid) | `POST /members/501/borrow` | 200 |
| 6 | Fines (no fines yet) | `GET /members/501/fines` | 200 |
| 7 | Return book (2 days late) | `POST /members/501/return` | 200 |
| 8 | Fines after late return | `GET /members/501/fines` | 200 |
| 9 | INVALID: missing title | `POST /books` | 400 |
| 10 | INVALID: wrong type total_copies | `POST /books` | 400 |
| 11 | INVALID: bad ISBN length | `POST /books` | 400 |
| 12 | INVALID: unknown ISBN | `GET /books/0000000000000` | 404 |
| 13 | INVALID: borrow missing isbn field | `POST /members/501/borrow` | 400 |
| 14 | INVALID: borrow unknown ISBN | `POST /members/501/borrow` | 404 |
| 15 | INVALID: fines unknown member | `GET /members/999/fines` | 404 |
| 16 | Borrow last copy (member 502) | `POST /members/502/borrow` | 200 |
| 17 | INVALID: borrow with 0 copies left (member 503) | `POST /members/503/borrow` | 400 |
| 18 | INVALID: return a book not borrowed | `POST /members/501/return` | 400 |
| 19 | INVALID: return negative days_overdue | `POST /members/502/return` | 400 |

## Detailed request / response pairs

### 1. Add book (valid)

- **Method:** POST
- **Path:** `/books`
- **Request body:** `{"title":"Clean Code","isbn":"9780132350884","author":"R. Martin","total_copies":1}`
- **Status:** 201
- **Response body:** `{"author":"R. Martin","available_copies":1,"isbn":"9780132350884","title":"Clean Code"}`

### 2. Add second book

- **Method:** POST
- **Path:** `/books`
- **Request body:** `{"title":"Refactoring","isbn":"9780134757599","author":"M. Fowler","total_copies":2}`
- **Status:** 201
- **Response body:** `{"author":"M. Fowler","available_copies":2,"isbn":"9780134757599","title":"Refactoring"}`

### 3. Get book

- **Method:** GET
- **Path:** `/books/9780132350884`
- **Request body:** _none_
- **Status:** 200
- **Response body:** `{"author":"R. Martin","available_copies":1,"isbn":"9780132350884","title":"Clean Code"}`

### 4. List books

- **Method:** GET
- **Path:** `/books`
- **Request body:** _none_
- **Status:** 200
- **Response body:** `[{"author":"R. Martin","available_copies":1,"isbn":"9780132350884","title":"Clean Code"},{"author":"M. Fowler","available_copies":2,"isbn":"9780134757599","title":"Refactoring"}]`

### 5. Borrow (valid)

- **Method:** POST
- **Path:** `/members/501/borrow`
- **Request body:** `{"isbn":"9780132350884"}`
- **Status:** 200
- **Response body:** `{"available_copies":0,"isbn":"9780132350884"}`

### 6. Fines (no fines yet)

- **Method:** GET
- **Path:** `/members/501/fines`
- **Request body:** _none_
- **Status:** 200
- **Response body:** `{"member_id":"501","tier":"None","total_fine":0}`

### 7. Return book (2 days late)

- **Method:** POST
- **Path:** `/members/501/return`
- **Request body:** `{"isbn":"9780132350884","days_overdue":2}`
- **Status:** 200
- **Response body:** `{"available_copies":1,"isbn":"9780132350884"}`

### 8. Fines after late return

- **Method:** GET
- **Path:** `/members/501/fines`
- **Request body:** _none_
- **Status:** 200
- **Response body:** `{"member_id":"501","tier":"Low","total_fine":20}`

### 9. INVALID: missing title

- **Method:** POST
- **Path:** `/books`
- **Request body:** `{"isbn":"9780132350884","author":"X"}`
- **Status:** 400
- **Response body:** `{"error":"Missing required field: 'title'."}`

### 10. INVALID: wrong type total_copies

- **Method:** POST
- **Path:** `/books`
- **Request body:** `{"title":"T","isbn":"9780132350891","total_copies":"two"}`
- **Status:** 400
- **Response body:** `{"error":"'total_copies' must be an integer >= 1."}`

### 11. INVALID: bad ISBN length

- **Method:** POST
- **Path:** `/books`
- **Request body:** `{"title":"T","isbn":"123"}`
- **Status:** 400
- **Response body:** `{"error":"'isbn' must be exactly 13 numeric digits."}`

### 12. INVALID: unknown ISBN

- **Method:** GET
- **Path:** `/books/0000000000000`
- **Request body:** _none_
- **Status:** 404
- **Response body:** `{"error":"Book with ISBN '0000000000000' not found."}`

### 13. INVALID: borrow missing isbn field

- **Method:** POST
- **Path:** `/members/501/borrow`
- **Request body:** `{}`
- **Status:** 400
- **Response body:** `{"error":"Missing required field: 'isbn'."}`

### 14. INVALID: borrow unknown ISBN

- **Method:** POST
- **Path:** `/members/501/borrow`
- **Request body:** `{"isbn":"1111111111111"}`
- **Status:** 404
- **Response body:** `{"error":"Book with ISBN '1111111111111' not found."}`

### 15. INVALID: fines unknown member

- **Method:** GET
- **Path:** `/members/999/fines`
- **Request body:** _none_
- **Status:** 404
- **Response body:** `{"error":"Member '999' not found."}`

### 16. Borrow last copy (member 502)

- **Method:** POST
- **Path:** `/members/502/borrow`
- **Request body:** `{"isbn":"9780132350884"}`
- **Status:** 200
- **Response body:** `{"available_copies":0,"isbn":"9780132350884"}`

### 17. INVALID: borrow with 0 copies left (member 503)

- **Method:** POST
- **Path:** `/members/503/borrow`
- **Request body:** `{"isbn":"9780132350884"}`
- **Status:** 400
- **Response body:** `{"error":"No copies of 'Clean Code' are available."}`

### 18. INVALID: return a book not borrowed

- **Method:** POST
- **Path:** `/members/501/return`
- **Request body:** `{"isbn":"9780134757599"}`
- **Status:** 400
- **Response body:** `{"error":"Member '501' has not borrowed this book."}`

### 19. INVALID: return negative days_overdue

- **Method:** POST
- **Path:** `/members/502/return`
- **Request body:** `{"isbn":"9780132350884","days_overdue":-3}`
- **Status:** 400
- **Response body:** `{"error":"'days_overdue' must be a non-negative integer."}`

## Observations (informal test-design notes)

- **Valid paths:** all 6 endpoints return the documented status (201 create, 200 read/action).
- **Validation (400):** missing `title`, wrong-typed `total_copies`, malformed ISBN, missing `isbn` on borrow, and a negative `days_overdue` are all rejected with a descriptive `error` message.
- **Not found (404):** unknown ISBN (GET and borrow) and unknown member (fines) are reported correctly.
- **Business rules (400):** borrowing a book with 0 available copies, and returning a book the member never borrowed, are rejected.
- **Fine calculation:** a return 2 days late produced `total_fine = 2 x 10 = 20` and tier `Low` (1-7 days, from `fine_tier()` in Lab 6).
- **Ideas carried into automated tests:** 5-book borrow limit (not exercised manually), schema of `GET /books`, duplicate ISBN (409).
