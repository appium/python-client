"""Samples of docs/drivers/espresso.md; each section is included into the page."""

from appium.drivers.espresso import EspressoBy, EspressoDriver, EspressoOptions
from appium.webdriver.common.appiumby import AppiumBy


def session() -> None:
    # --8<-- [start:session]
    options = EspressoOptions()
    options.device_name = 'Android Emulator'
    options.app = '/path/to/app.apk'
    driver = EspressoDriver('http://127.0.0.1:4723', options=options)
    try:
        driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'login').click()
        print(driver.page_source)
    finally:
        driver.quit()
    # --8<-- [end:session]


def locators(driver: EspressoDriver) -> None:
    # --8<-- [start:locators]
    driver.find_element(EspressoBy.ANDROID_VIEWTAG, 'login_tag')
    driver.find_element(EspressoBy.ANDROID_TEXT, 'Log in')
    driver.find_element(EspressoBy.ANDROID_VIEW_MATCHER, '{"name": "withText", "args": "Log in"}')
    driver.find_element(EspressoBy.ANDROID_DATA_MATCHER, '{"name": "hasEntry", "args": ["title", "Log in"]}')
    # --8<-- [end:locators]


def apps(driver: EspressoDriver) -> None:
    # --8<-- [start:apps]
    driver.activate_app('com.example.app')
    print(driver.query_app_state('com.example.app'), driver.current_package)
    # --8<-- [end:apps]


def mobile_commands(driver: EspressoDriver) -> None:
    # --8<-- [start:mobile]
    # Espresso specific commands go through execute_script
    driver.execute_script('mobile: backdoor', {'target': 'activity', 'methods': [{'name': 'getTitle'}]})
    # --8<-- [end:mobile]
