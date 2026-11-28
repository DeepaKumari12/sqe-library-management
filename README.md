# SQE Library Management

This project is a Library Management System developed as part of the Software Quality Engineering Lab. The system will manage books and library members and will provide basic book borrowing and returning functionality.

## Badges

<!-- CI badge will be added here in Lab 14 -->

## Installation

1. Clone the repository:
```bash
   git clone https://github.com/DeepaKumari12/sqe-library-management.git
   cd sqe-library-management
```
2. Ensure Python 3.10+ is installed:
```bash
   python --version
```
3. (Optional) Create and activate a virtual environment:
```bash
   python -m venv venv
   venv\Scripts\activate
```

## Running Tests

<!-- Placeholder: test suite will be added in a later lab -->
```bash
python -m pytest
```

## Running the Web UI and Selenium tests (Lab 13)

```bash
pip install -r requirements.txt

# start the LibraryHub front-end (open http://127.0.0.1:5000)
python src/webapp/app.py

# UI journeys with a visible browser window (Chrome by default)
python -m pytest tests/test_ui_journeys.py

# same journeys without a window (what CI will use in Lab 14)
python -m pytest tests/test_ui_journeys.py --headless

# use Firefox instead of Chrome
python -m pytest tests/test_ui_journeys.py --browser firefox
```

See `docs/selenium-notes.md` for the explicit-wait vs. `sleep()` experiment.

## License

This project is licensed under the MIT License.