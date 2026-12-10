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
BASE_URL = "https://www.demo.guru99.com/V4/"
VALID_USER_ID = "mngr670320"
VALID_PASSWORD = "rugUqYs"
INVALID_USER_ID = "invalid123"
INVALID_PASSWORD = "wrong123"
WAIT_TIME = 15
OBSERVE_SECONDS = float(os.environ.get("SELENIUM_OBSERVE_SECONDS", "2"))
LOGIN_HOLD_SECONDS = 3
MANAGER_PATH = "/manager/"
USER_ID = (By.NAME, "uid")
PASSWORD = (By.NAME, "password")
LOGIN_BUTTON = (By.NAME, "btnLogin")
RESET_BUTTON = (By.NAME, "btnReset")

TEST_CREDENTIALS = {
    "TC_LOGIN_001": ("", ""),
    "TC_LOGIN_002": (VALID_USER_ID, VALID_PASSWORD),
    "TC_LOGIN_003": (INVALID_USER_ID, VALID_PASSWORD),
    "TC_LOGIN_004": (VALID_USER_ID, INVALID_PASSWORD),
    "TC_LOGIN_005": (INVALID_USER_ID, INVALID_PASSWORD),
    "TC_LOGIN_006": ("", ""),
    "TC_LOGIN_007": ("", VALID_PASSWORD),
    "TC_LOGIN_008": (VALID_USER_ID, ""),
    "TC_LOGIN_009": (VALID_USER_ID + " ", VALID_PASSWORD),
    "TC_LOGIN_010": (VALID_USER_ID, VALID_PASSWORD + " "),
    "TC_LOGIN_011": (VALID_USER_ID, VALID_PASSWORD),
    "TC_LOGIN_012": ("", VALID_PASSWORD),
    "TC_LOGIN_013": (VALID_USER_ID, VALID_PASSWORD),
    "TC_LOGIN_014": (VALID_USER_ID.upper(), VALID_PASSWORD),
    "TC_LOGIN_015": (VALID_USER_ID, VALID_PASSWORD.upper()),
}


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

    header = [column.strip() for column in rows[header_index]]
    cases = []
    for values in rows[header_index + 1 :]:
        if not values or not re.fullmatch(r"TC_LOGIN_\d{3}", values[0].strip()):
            continue
        case = dict(zip(header, values))
        case["id"] = case["TC ID"].strip()
        case["description"] = case["Test Case"].strip()
        if case["id"] not in TEST_CREDENTIALS:
            raise ValueError(f"No credentials configured for {case['id']}")
        case["credentials"] = {
            "userid": TEST_CREDENTIALS[case["id"]][0],
            "password": TEST_CREDENTIALS[case["id"]][1],
        }
        cases.append(case)

    if len(cases) != 15:
        raise ValueError(f"Expected 15 test cases in {DATA_FILE}, found {len(cases)}")

    return cases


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

    time.sleep(LOGIN_HOLD_SECONDS)
    result, response = submit_and_get_outcome(driver)

    if test_id in {"TC_LOGIN_002", "TC_LOGIN_009", "TC_LOGIN_013"}:
        if result == "alert":
            driver.switch_to.alert.accept()
            actual = f"Login was rejected; alert: {response}"
            record_property("actual_result", actual)
            pytest.fail(actual)
        if result != "success":
            actual = "No login response; browser remained on the current page."
            record_property("actual_result", actual)
            pytest.fail(actual)
        actual = "Login succeeded; Manager page displayed."
        record_property("actual_result", actual)
        return

    if result == "success":
        actual = "Login succeeded unexpectedly; Manager page displayed."
        record_property("actual_result", actual)
        pytest.fail(actual)
    if result != "alert":
        actual = "No error alert appeared; browser remained on the current page."
        record_property("actual_result", actual)
        pytest.fail(actual)

    driver.switch_to.alert.accept()
    actual = f"Login rejected; alert: {response}"
    record_property("actual_result", actual)
    assert MANAGER_PATH not in driver.current_url
    assert "not valid" in response.casefold()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, *sys.argv[1:]]))
