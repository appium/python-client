"""Samples of docs/drivers/mac2.md; each section is included into the page."""

from appium.drivers.mac2 import Mac2By, Mac2Driver, Mac2Options
from appium.webdriver.common.appiumby import AppiumBy


def session() -> None:
    # --8<-- [start:session]
    options = Mac2Options()
    options.bundle_id = 'com.apple.TextEdit'  # without it the session starts on Finder
    driver = Mac2Driver('http://127.0.0.1:4723', options=options)
    try:
        driver.find_element(AppiumBy.CLASS_NAME, 'XCUIElementTypeTextView').send_keys('hello')
        print(driver.page_source)
    finally:
        driver.quit()
    # --8<-- [end:session]


def locators(driver: Mac2Driver) -> None:
    # --8<-- [start:locators]
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'save')
    driver.find_element(Mac2By.IOS_PREDICATE, 'label == "Save"')
    driver.find_element(Mac2By.IOS_CLASS_CHAIN, '**/XCUIElementTypeButton[`label == "Save"`]')
    # --8<-- [end:locators]


def mobile_commands(driver: Mac2Driver) -> None:
    # --8<-- [start:mobile]
    driver.execute_script('macos: click', {'x': 100, 'y': 100})
    driver.execute_script('macos: keys', {'keys': ['a', 'b']})
    # --8<-- [end:mobile]
