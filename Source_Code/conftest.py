import csv
import os
import time

import pytest


DATA_FILE = os.path.join(os.path.dirname(__file__), "data_test.csv")
BETWEEN_TESTS_SECONDS = float(os.environ.get("SELENIUM_BETWEEN_TESTS_SECONDS", "2"))
results = []


def pytest_collection_finish(session):
    items = [
        item for item in session.items
        if hasattr(item, "callspec") and "case" in item.callspec.params
    ]
    if not items:
        return

    print(f"Loaded {len(items)} test cases from data_test.csv:")
    for item in items:
        case = item.callspec.params["case"]
        print(f"  {item.callspec.id}: {case['description']}")
    print(f"collected {len(items)} items")
    print("BẮT ĐẦU QUÁ TRÌNH KIỂM THỬ", flush=True)
    time.sleep(1.5)
    time.sleep(1)


def pytest_report_teststatus(report, config):
    if report.when == "call":
        return "", "", ""


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    if hasattr(item, "callspec") and "case" in item.callspec.params:
        print(f"[{item.callspec.id}] ... ", end="", flush=True)
    yield


def update_csv_result(result):
    rows = read_data_rows()
    header_index = next(
        (index for index, row in enumerate(rows)
         if row and row[0].strip() == "TC ID"),
        None,
    )
    if header_index is None:
        raise ValueError(f"Could not find the 'TC ID' header in {DATA_FILE}")

    headers = [header.strip() for header in rows[header_index]]
    try:
        id_index = headers.index("TC ID")
        status_index = headers.index("Status")
    except ValueError as exc:
        raise ValueError(
            "CSV must contain 'TC ID' and 'Status' columns"
        ) from exc
    actual_index = next(
        (index for index, header in enumerate(headers)
         if header == "Actual Result" or header.startswith("Actual Result ")),
        None,
    )
    if actual_index is None:
        raise ValueError("CSV must contain an 'Actual Result' column")

    for row in rows[header_index + 1:]:
        if not row or row[0].strip() != result["id"]:
            continue
        row.extend([""] * (len(headers) - len(row)))
        row[actual_index] = result["actual_result"] or result["detail"]
        row[status_index] = result["status"]
        break
    else:
        raise ValueError(f"Could not find {result['id']} in {DATA_FILE}")

    try:
        with open(DATA_FILE, "w", newline="", encoding="utf-8-sig") as csv_file:
            csv.writer(csv_file).writerows(rows)
    except PermissionError as exc:
        raise PermissionError(
            f"Cannot update test results in {DATA_FILE}. Close the CSV in other "
            "applications and make sure the file is writable, then rerun pytest."
        ) from exc


def read_data_rows():
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            with open(DATA_FILE, encoding=encoding, newline="") as csv_file:
                return list(csv.reader(csv_file))
        except UnicodeDecodeError:
            continue
    raise UnicodeError(f"Unable to decode CSV file: {DATA_FILE}")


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


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_teardown(item, nextitem):
    yield
    if not hasattr(item, "callspec") or "case" not in item.callspec.params:
        return

    test_id = item.callspec.id
    result = next(
        (result for result in reversed(results) if result["id"] == test_id),
        None,
    )
    if result is None:
        return

    update_csv_result(result)
    outcome = "PASSED" if result["status"] == "Pass" else "FAILED"
    print(outcome, flush=True)
    if nextitem is not None and BETWEEN_TESTS_SECONDS > 0:
        time.sleep(BETWEEN_TESTS_SECONDS)


def pytest_sessionfinish(session, exitstatus):
    if not results:
        return

    passed = sum(result["status"] == "Pass" for result in results)
    failed = sum(result["status"] == "Fail" for result in results)
    print(f"Test summary: {passed} passed, {failed} failed")
