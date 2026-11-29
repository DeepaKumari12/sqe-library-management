class LibraryIOError(Exception):
    """Raised when the library catalog cannot be written to disk."""
    pass


# Fine tier cut-offs (days overdue) — named per python:S109
FINE_TIER_LOW_MAX = 7
FINE_TIER_MEDIUM_MAX = 14
FINE_TIER_HIGH_MAX = 30


def fine_tier(days_overdue):
    """Map days overdue to a fine tier label."""
    if not isinstance(days_overdue, int):
        raise TypeError("days_overdue must be a whole number of days.")
    if days_overdue < 0:
        raise ValueError("days_overdue cannot be negative.")
    if days_overdue == 0:
        return "None"
    if 1 <= days_overdue <= FINE_TIER_LOW_MAX:
        return "Low"
    if (FINE_TIER_LOW_MAX + 1) <= days_overdue <= FINE_TIER_MEDIUM_MAX:
        return "Medium"
    if (FINE_TIER_MEDIUM_MAX + 1) <= days_overdue <= FINE_TIER_HIGH_MAX:
        return "High"
    return "Severe"


class Library:
    """Tracks member loans and the book catalog."""

    MAX_BOOKS_PER_MEMBER = 5

    def __init__(self):
        self.member_loans = {}
        self.catalog = {}  # item_id/isbn -> Book

    def borrow_book(self, member_id, isbn):
        """Register a new loan for member_id."""
        current = self.member_loans.get(member_id, 0)
        if current >= self.MAX_BOOKS_PER_MEMBER:
            raise ValueError(
                f"Member '{member_id}' already has the maximum of "
                f"{self.MAX_BOOKS_PER_MEMBER} books on loan."
            )
        self.member_loans[member_id] = current + 1
        return self.member_loans[member_id]

    def add_book(self, book):
        """Add a Book to the catalog, keyed by its item_id/isbn."""
        self.catalog[book.item_id] = book

    def total_available_copies(self):
        """Sum of available_copies across every book in the catalog."""
        return sum(book.available_copies for book in self.catalog.values())

    def export_catalog(self, path):
        """Write the book catalog to disk, one line per book.

        Raises:
            LibraryIOError: if the file cannot be written (wraps the
            original OSError so callers never see the raw OSError).
        """
        try:
            with open(path, "w", encoding="utf-8") as f:
                for book in self.catalog.values():
                    line = "{},{},{}/{}\n".format(
                        book.title, book.item_id,
                        book.available_copies, book.total_copies,
                    )
                    f.write(line)
        except OSError as e:
            raise LibraryIOError(
                f"Failed to export catalog to '{path}': {e}"
            ) from e


def validate_isbn(isbn):
    """Validate that isbn is exactly 13 numeric digits."""
    return isinstance(isbn, str) and len(isbn) == 13 and isbn.isdigit()git add src/library/library.py
git commit -m "refactor(library): extract magic numbers and use f-strings per python:S109"
git push -u origin refactor/sonar-code-smells