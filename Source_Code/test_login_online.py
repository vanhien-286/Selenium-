import csv
import os
import re
import sys
import time

import pytest
from selenium import webdriver
from selenium.common.exceptions import NoAlertPresentException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


DATA_FILE = os.path.join(os.path.dirname(__file__), "data_web.csv")
WAIT_TIME = 15
OBSERVE_SECONDS = float(os.environ.get("SELENIUM_OBSERVE_SECONDS", "2"))
TC8_ALERT_HOLD_SECONDS = 10
MANAGER_PATH = "/manager/"
USER_ID = (By.NAME, "uid")
PASSWORD = (By.NAME, "password")
LOGIN_BUTTON = (By.NAME, "btnLogin")
RESET_BUTTON = (By.NAME, "btnReset")


def load_test_cases():
    rows = None
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            with open(DATA_FILE, encoding=encoding, newline="") as csv_file:
                rows = list(csv.reader(csv_file))
            break
        except UnicodeDecodeError:
            continue

    if rows is None:
        raise UnicodeError(f"Unable to decode test data CSV: {DATA_FILE}")

    header_index = next(
        (i for i, row in enumerate(rows) if row and row[0].strip() == "TC ID"),
        None,
    )
    if header_index is None:
        raise ValueError(f"Could not find the 'TC ID' header in {DATA_FILE}")

    global BASE_URL
    BASE_URL = next(
        (row[1].strip() for row in rows[:header_index]
         if len(row) > 1 and row[0].strip() == "URL"),
        None,
    )
    if not BASE_URL:
        raise ValueError(f"Could not find the website URL in {DATA_FILE}")
    header = [column.strip() for column in rows[header_index]]
    cases = []
    for values in rows[header_index + 1 :]:
        if not values or not re.fullmatch(r"TC_LOGIN_\d{3}", values[0].strip()):
            continue
        case = dict(zip(header, values))
        case["id"] = case["TC ID"].strip()
        case["description"] = case["Test Case"].strip()
        case["credentials"] = parse_credentials(case.get("Test Data", ""))
        cases.append(case)

    if len(cases) != 15:
        raise ValueError(f"Expected 15 test cases in {DATA_FILE}, found {len(cases)}")

    print(f"Loaded {len(cases)} test cases from {os.path.basename(DATA_FILE)}:")
    for case in cases:
        print(f"  {case['id']}: {case['description']}")
    return cases


def parse_credentials(test_data):
    credentials = {"userid": "", "password": ""}
    for line in test_data.splitlines():
        label, separator, value = line.partition(":")
        key = label.strip().casefold()
        if not separator or key not in credentials:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if value.casefold() in {"r?ng", "rong", "empty"}:
            value = ""
        credentials[key] = value
    return credentials


TEST_CASES = load_test_cases()


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.set_capability("unhandledPromptBehavior", "ignore")
    browser = webdriver.Chrome(options=options)
    browser.set_page_load_timeout(WAIT_TIME)
    try:
        yield browser
    finally:
        if OBSERVE_SECONDS > 0:
            time.sleep(OBSERVE_SECONDS)
        browser.quit()


def open_login_page(driver):
    driver.get(BASE_URL)


def submit_and_get_outcome(driver):
    def outcome(browser):
        try:
            alert = browser.switch_to.alert
            return "alert", alert.text.strip()
        except NoAlertPresentException:
            if MANAGER_PATH in browser.current_url:
                return "success", browser.current_url
            return False

    try:
        return WebDriverWait(driver, 4).until(outcome)
    except TimeoutException:
        return "no_response", driver.current_url


@pytest.mark.parametrize("case", TEST_CASES, ids=lambda case: case["id"])
def test_login_function(driver, case, record_property):
    test_id = case["id"]
    credentials = case["credentials"]
    wait = WebDriverWait(driver, WAIT_TIME)
    open_login_page(driver)

    user_id = wait.until(EC.presence_of_element_located(USER_ID))
    password = wait.until(EC.presence_of_element_located(PASSWORD))
    buttons = driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], input[type='reset']")

    if test_id == "TC_LOGIN_001":
        assert user_id.is_displayed() and password.is_displayed()
        assert len(buttons) == 2
        record_property("actual_result", "Login page displays UserID, Password, Login and Reset.")
        return

    if test_id == "TC_LOGIN_011":
        if credentials["userid"]:
            user_id.send_keys(credentials["userid"])
        if credentials["password"]:
            password.send_keys(credentials["password"])
        driver.find_element(*RESET_BUTTON).click()
        actual = f"After Reset: UserID={user_id.get_attribute('value')!r}, Password={password.get_attribute('value')!r}"
        record_property("actual_result", actual)
        assert user_id.get_attribute("value") == ""
        assert password.get_attribute("value") == ""
        return

    if test_id == "TC_LOGIN_012":
        password.send_keys(credentials["password"])
        actual = f"Password input type is {password.get_attribute('type')!r}."
        record_property("actual_result", actual)
        assert password.get_attribute("type") == "password"
        return

    if credentials["userid"]:
        user_id.send_keys(credentials["userid"])
    if credentials["password"]:
        password.send_keys(credentials["password"])

    if test_id == "TC_LOGIN_013":
        password.send_keys("\n")
    else:
        wait.until(EC.element_to_be_clickable(LOGIN_BUTTON)).click()

    result, response = submit_and_get_outcome(driver)

    if test_id in {"TC_LOGIN_002", "TC_LOGIN_009", "TC_LOGIN_013"}:
        if result == "alert":
            driver.switch_to.alert.accept()
            actual = f"Login was rejected; alert: {response}"
            record_property("actual_result", actual)
            pytest.fail(actual)
        if result != "success":
            actual = f"No login response; browser remained at {response}"
            record_property("actual_result", actual)
            pytest.fail(actual)
        actual = f"Login succeeded; Manager page URL: {response}"
        record_property("actual_result", actual)
        return

    if result == "success":
        actual = f"Login succeeded unexpectedly; Manager page URL: {response}"
        record_property("actual_result", actual)
        pytest.fail(actual)
    if result != "alert":
        actual = f"No error alert appeared; browser remained at {response}"
        record_property("actual_result", actual)
        pytest.fail(actual)

    if test_id == "TC_LOGIN_008":
        time.sleep(TC8_ALERT_HOLD_SECONDS)
    driver.switch_to.alert.accept()
    actual = f"Login rejected; alert: {response}"
    record_property("actual_result", actual)
    assert MANAGER_PATH not in driver.current_url
    assert "not valid" in response.casefold()


if __name__ == "__main__":
    raise SystemExit(pytest.main(["-s", "-v", __file__, *sys.argv[1:]]))
