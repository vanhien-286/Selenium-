import csv
import os

import pytest


results = []


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call":
        properties = dict(item.user_properties)
        detail = "" if report.passed else str(report.longrepr).splitlines()[-1][:200]
        results.append({
            "id": item.callspec.id,
            "status": "Pass" if report.passed else "Fail",
            "actual_result": properties.get("actual_result", ""),
            "detail": detail,
        })


def pytest_sessionfinish(session, exitstatus):
    if not results:
        return
    result_file = os.path.join(os.path.dirname(__file__), "test_result.csv")
    with open(result_file, "w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=["id", "status", "actual_result", "detail"],
        )
        writer.writeheader()
        writer.writerows(results)
