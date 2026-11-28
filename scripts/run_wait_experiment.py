"""Run the Task 3 wait experiment N times and print a Markdown table.

Usage:  python scripts/run_wait_experiment.py [runs] [extra pytest args...]
Example: python scripts/run_wait_experiment.py 5 --headless --browser firefox
"""
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
runs = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 5
extra = [a for a in sys.argv[1:] if not a.isdigit()]

results = {}   # test name -> list of "PASS"/"FAIL"
for i in range(runs):
    with tempfile.TemporaryDirectory() as tmp:
        xml_path = os.path.join(tmp, "result.xml")
        subprocess.run(
            [sys.executable, "-m", "pytest", "tests/test_wait_experiment.py",
             "-q", "--tb=no", f"--junitxml={xml_path}", *extra],
            cwd=ROOT, env={**os.environ, "RUN_WAIT_EXPERIMENT": "1"},
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for case in ET.parse(xml_path).getroot().iter("testcase"):
            failed = case.find("failure") is not None or case.find("error") is not None
            results.setdefault(case.get("name"), []).append("FAIL" if failed else "PASS")
    print(f"run {i + 1}/{runs} done", file=sys.stderr)

print("| Strategy | " + " | ".join(f"Run {i + 1}" for i in range(runs)) + " | Passed |")
print("|---|" + "---|" * (runs + 1))
for name, outcomes in results.items():
    print(f"| `{name}` | " + " | ".join(outcomes) + f" | {outcomes.count('PASS')}/{runs} |")
