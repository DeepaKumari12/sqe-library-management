# Lab 13 – Selenium Notes: explicit waits vs. `sleep()`

## Setup of the experiment

| Item | Value |
|---|---|
| App under test | LibraryHub front-end (`src/webapp/`) on top of the Lab 12 API |
| Artificial latency | `POST /members/<id>/borrow` sleeps **1.0 s** before answering (`create_app(borrow_delay=1.0)`) |
| Scenario | Add a book with 3 copies, click **Borrow**, expect *Available* to go from 3 → 2 |
| Repetitions | 5 runs per strategy (`python scripts/run_wait_experiment.py 5 --headless`) |
| Environment | Firefox 161.0, geckodriver 0.37.1, Selenium 4.54.0, Python 3.12, headless |
| Code | `tests/test_wait_experiment.py` (skipped unless `RUN_WAIT_EXPERIMENT=1`) |

The UI only updates the *Available* cell **after** the API response arrives, so
anything that reads the cell too early sees the old value (3).

## Results (5 runs)

| Strategy | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Passed |
|---|---|---|---|---|---|---|
| `test_explicit_wait` – `WebDriverWait` (timeout 5 s) | PASS | PASS | PASS | PASS | PASS | **5/5** |
| `test_no_wait` – read the cell right after the click | FAIL | FAIL | FAIL | FAIL | FAIL | **0/5** |
| `test_sleep_too_short` – `time.sleep(0.2)` | FAIL | FAIL | FAIL | FAIL | FAIL | **0/5** |
| `test_sleep_equal_to_latency` – `time.sleep(1.0)` | PASS | PASS | PASS | PASS | PASS | **5/5** |

I repeated the `sleep(1.0)` variant 15 more times on its own: **15/15 passed**
(20/20 in total).

Failure message of the bad variants: `assert 3 == 2` – the page still showed the
old count when the test looked at it.

## What the pattern shows

1. **Explicit wait is reliable.** `WebDriverWait` polls until the cell shows `2`
   and continues the moment it does. It passed 5/5 and costs only as much time
   as the API actually needs.
2. **No wait and a too-short sleep fail every time, not "intermittently".** With a
   1 s latency, 0 s and 0.2 s are both far too early, so the failure was
   deterministic in my runs. The lab handout predicts *intermittent* failures; that
   only happens when the sleep is close to the real latency or the latency varies.
   I did not observe intermittent failures in this setup.
3. **`sleep(1.0)` passed, but that does not make it a good test.** It passed
   20/20 only because the sleep happens to match the latency I configured, plus a
   few milliseconds of Selenium round-trips in the page object. If the latency
   becomes 1.2 s, or the CI machine is slower, this test would fail, and if the
   API gets faster the test just wastes time. (This last sentence is reasoning,
   not something I measured.)
4. **Rule adopted in this project:** no `time.sleep()` in page objects or journey
   tests. Anything that depends on an API response uses
   `CatalogPage.wait_for_available_copies()` / `error_message()` which are
   built on `WebDriverWait` + `expected_conditions`. `implicitly_wait` is kept at 0
   so implicit and explicit waits are never mixed.

## How to reproduce

```bash
pip install -r requirements.txt
python scripts/run_wait_experiment.py 5 --headless      # prints the table above
# or a single run:
RUN_WAIT_EXPERIMENT=1 python -m pytest tests/test_wait_experiment.py --headless
```

(On Windows PowerShell use `$env:RUN_WAIT_EXPERIMENT=1` before the pytest command.)
