"""Samples of docs/plugins/detox-xcuitest.md; each section is included into the page."""

# isort: off
# --8<-- [start:imports]
from datetime import datetime, timezone

from appium.drivers.xcuitest import XCUITestDriver, XCUITestOptions
from appium.plugins.detox_xcuitest import (
    DetoxBy,
    DetoxConfig,
    DetoxContext,
    DetoxOption,
    DetoxXcuitestMixin,
    DetoxXcuitestPlugin,
)
from appium.webdriver.common.appiumby import AppiumBy
# --8<-- [end:imports]
# isort: on


def session() -> None:
    # --8<-- [start:session]
    class DetoxOptions(XCUITestOptions, DetoxOption):
        pass

    options = DetoxOptions().load_capabilities({'appium:udid': '<simulator udid>', 'appium:app': '/path/to/MyApp.app'})
    options.detox = True  # or DetoxConfig(connect_timeout=60000)
    driver = XCUITestDriver('http://127.0.0.1:4723', options=options)
    try:
        driver.switch_to.context(DetoxContext.DETOX)  # waits for the app to connect
    finally:
        driver.quit()
    # --8<-- [end:session]


def config() -> None:
    # --8<-- [start:config]
    options = XCUITestOptions()
    config = DetoxConfig(connect_timeout=60000, max_timer_wait=2000, blacklist_urls=['.*analytics.*'])
    options.set_capability('appium:detox', config.to_dict())
    # --8<-- [end:config]


def elements(driver: XCUITestDriver) -> None:
    # --8<-- [start:elements]
    driver.switch_to.context(DetoxContext.DETOX)
    driver.implicitly_wait(5)

    field = driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'name-field')
    field.send_keys('hello')
    driver.find_element(DetoxBy.PREDICATE, "type == 'UIButton' AND label == 'Save'").click()

    driver.switch_to.context(DetoxContext.NATIVE_APP)  # alerts, app management and so on stay with XCUITest
    # --8<-- [end:elements]


def gestures(driver: XCUITestDriver) -> None:
    # --8<-- [start:gestures]
    detox = DetoxXcuitestPlugin(driver)
    driver.switch_to.context(DetoxContext.DETOX)

    table = driver.find_element(DetoxBy.CLASS_NAME, 'UITableView')
    detox.detox_scroll(table, 300)
    detox.detox_scroll_to(table, 'top')
    detox.detox_swipe(table, 'up', speed='slow', offset=0.5)

    slider = driver.find_element(DetoxBy.CLASS_NAME, 'UISlider')
    detox.detox_adjust_slider(slider, 0.25)

    date = driver.find_element(DetoxBy.CLASS_NAME, 'UIDatePicker')
    detox.detox_set_date_picker(date, datetime.now(timezone.utc))

    print(detox.detox_status())  # what Detox is waiting for
    # --8<-- [end:gestures]


def mixin() -> None:
    # --8<-- [start:mixin]
    class DetoxDriver(XCUITestDriver, DetoxXcuitestMixin):
        pass

    options = XCUITestOptions().load_capabilities({'appium:udid': '<simulator udid>', 'appium:app': '/path/to/MyApp.app'})
    options.set_capability('appium:detox', True)
    driver = DetoxDriver('http://127.0.0.1:4723', options=options)
    driver.switch_to.context(DetoxContext.DETOX)
    driver.detox_reload_react_native()
    # --8<-- [end:mixin]
