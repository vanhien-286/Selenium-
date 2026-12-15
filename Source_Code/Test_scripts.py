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

DATA_FILE = os.path.join(os.path.dirname(__file__), "data_test.csv")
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
    if "Expected Result" not in header:
        raise ValueError(f"CSV must contain an 'Expected Result' column: {DATA_FILE}")

    cases = []
    for values in rows[header_index + 1 :]:
        if not values or not re.fullmatch(r"TC_LOGIN_\d{3}", values[0].strip()):
            continue
        case = dict(zip(header, values))
        case["id"] = case["TC ID"].strip()
        case["description"] = case["Test Case"].strip()
        case["expected_result"] = case["Expected Result"].strip()
        if not case["expected_result"]:
            raise ValueError(f"Missing Expected Result for {case['id']}")
        if case["id"] not in TEST_CREDENTIALS:
            raise ValueError(f"No credentials configured for {case['id']}")
        case["credentials"] = {
            "userid": TEST_CREDENTIALS[case["id"]][0],
            "password": TEST_CREDENTIALS[case["id"]][1],
        }
        cases.append(case)

    return cases


TEST_CASES = load_test_cases()


def expected_behavior(case):
    expected = case["expected_result"].casefold()
    if "trang login" in expected:
        return "page"
    if "reset" in expected:
        return "reset"
    if "password" in expected and "che" in expected:
        return "masked_password"
    if "not valid" in expected:
        return "rejected_login"
    if "manager" in expected:
        return "successful_login"
    raise ValueError(
        f"Unsupported Expected Result for {case['id']}: {case['expected_result']}"
    )


def cases_with_behavior(behavior):
    result = []
    for case in TEST_CASES:
        if expected_behavior(case) == behavior:
            result.append(case)

    return result


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")  
    options.add_argument("--no-sandbox") #Tắt cơ chế Sandbox của Chrome. Sandbox là cơ chế bảo mật giúp cô lập các tiến trình của trình duyệt, hạn chế tác động của mã độc đến hệ thống.
    options.add_argument("--disable-dev-shm-usage") #Yêu cầu Chrome không sử dụng /dev/shm theo cách mặc định mà chuyển sang sử dụng vùng lưu trữ tạm khác.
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


def open_login_form(driver):
    wait = WebDriverWait(driver, WAIT_TIME)
    open_login_page(driver)
    user_id = wait.until(EC.presence_of_element_located(USER_ID))
    password = wait.until(EC.presence_of_element_located(PASSWORD))
    return wait, user_id, password


def enter_credentials(user_id, password, credentials):
    if credentials["userid"]:
        user_id.send_keys(credentials["userid"])
    if credentials["password"]:
        password.send_keys(credentials["password"])


def expected_alert_message(case):
    match = re.search(r'"([^"]+)"', case["expected_result"])
    if match is None:
        raise ValueError(
            f"Expected Result for {case['id']} does not specify an alert message"
        )
    return match.group(1).strip()


@pytest.mark.parametrize(
    "case", cases_with_behavior("page"), ids=lambda case: case["id"]
)
def test_login_page_elements(driver, case, record_property):
    _, user_id, password = open_login_form(driver)
    buttons = driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], input[type='reset']")
    assert user_id.is_displayed() and password.is_displayed()
    assert len(buttons) == 2
    record_property(
        "actual_result",
        "Login page displays UserID, Password, Login and Reset.",
    )


@pytest.mark.parametrize(
    "case", cases_with_behavior("reset"), ids=lambda case: case["id"]
)
def test_reset_button(driver, case, record_property):
    _, user_id, password = open_login_form(driver)
    enter_credentials(user_id, password, case["credentials"])
    driver.find_element(*RESET_BUTTON).click()
    actual = (
        f"After Reset: UserID={user_id.get_attribute('value')!r}, "
        f"Password={password.get_attribute('value')!r}"
    )
    record_property("actual_result", actual)
    assert user_id.get_attribute("value") == ""
    assert password.get_attribute("value") == ""


@pytest.mark.parametrize(
    "case", cases_with_behavior("masked_password"), ids=lambda case: case["id"]
)
def test_password_is_masked(driver, case, record_property):
    _, _, password = open_login_form(driver)
    password.send_keys(case["credentials"]["password"])
    actual = f"Password input type is {password.get_attribute('type')!r}."
    record_property("actual_result", actual)
    assert password.get_attribute("type") == "password"


def submit_login_case(driver, case, wait, user_id, password):
    enter_credentials(user_id, password, case["credentials"])
    if "enter" in case.get("Test Steps", "").casefold():
        password.send_keys("\n")
    else:
        wait.until(EC.element_to_be_clickable(LOGIN_BUTTON)).click()
    time.sleep(LOGIN_HOLD_SECONDS)
    return submit_and_get_outcome(driver)


@pytest.mark.parametrize(
    "case", cases_with_behavior("successful_login"), ids=lambda case: case["id"]
)
def test_login_expected_to_succeed(driver, case, record_property):
    wait, user_id, password = open_login_form(driver)
    result, response = submit_login_case(driver, case, wait, user_id, password)
    if result == "alert":
        driver.switch_to.alert.accept()
        actual = f"Login was rejected; alert: {response}"
        record_property("actual_result", actual)
        pytest.fail(actual)
    if result != "success":
        actual = "No login response; browser remained on the current page."
        record_property("actual_result", actual)
        pytest.fail(actual)
    record_property("actual_result", "Login succeeded; Manager page displayed.")


@pytest.mark.parametrize(
    "case", cases_with_behavior("rejected_login"), ids=lambda case: case["id"]
)
def test_login_with_invalid_credentials(driver, case, record_property):
    wait, user_id, password = open_login_form(driver)
    result, response = submit_login_case(driver, case, wait, user_id, password)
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
    assert response.casefold() == expected_alert_message(case).casefold()
    assert MANAGER_PATH not in driver.current_url


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, *sys.argv[1:]]))
