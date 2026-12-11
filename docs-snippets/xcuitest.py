"""Samples of docs/drivers/xcuitest.md; each section is included into the page."""

from appium.drivers.xcuitest import XCUITestBy, XCUITestDriver, XCUITestOptions
from appium.webdriver.common.appiumby import AppiumBy


def session() -> None:
    # --8<-- [start:session]
    options = XCUITestOptions()
    options.device_name = 'iPhone 16'
    options.platform_version = '18.5'
    options.app = '/path/to/app.app'
    driver = XCUITestDriver('http://127.0.0.1:4723', options=options)
    try:
        driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'login').click()
        print(driver.page_source)
    finally:
        driver.quit()
    # --8<-- [end:session]


def safari() -> None:
    # --8<-- [start:safari]
    options = XCUITestOptions()
    options.device_name = 'iPhone 16'
    options.bundle_id = 'com.apple.mobilesafari'  # or options.browser_name = 'Safari'
    driver = XCUITestDriver('http://127.0.0.1:4723', options=options)
    # --8<-- [end:safari]
    driver.quit()


def locators(driver: XCUITestDriver) -> None:
    # --8<-- [start:locators]
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'login')
    driver.find_element(XCUITestBy.IOS_PREDICATE, 'label == "Log in" AND enabled == 1')
    driver.find_element(XCUITestBy.IOS_CLASS_CHAIN, '**/XCUIElementTypeButton[`label == "Log in"`]')
    # --8<-- [end:locators]


def apps(driver: XCUITestDriver) -> None:
    # --8<-- [start:apps]
    driver.install_app('/path/to/app.app')
    driver.activate_app('com.example.app')
    print(driver.query_app_state('com.example.app'))
    driver.terminate_app('com.example.app')
    # --8<-- [end:apps]


def device(driver: XCUITestDriver) -> None:
    # --8<-- [start:device]
    driver.set_location(48.1, 11.5)
    driver.lock()
    driver.unlock()
    driver.shake()
    driver.press_button('home')
    # --8<-- [end:device]


def mobile_commands(driver: XCUITestDriver) -> None:
    # --8<-- [start:mobile]
    # a command without a method in the client goes through execute_script
    driver.execute_script('mobile: swipe', {'direction': 'up'})
    driver.execute_script('mobile: launchApp', {'bundleId': 'com.example.app'})
    # --8<-- [end:mobile]
