"""Samples of docs/drivers/flutter-integration.md; each section is included into the page."""

from appium.drivers.flutter_integration import FlutterBy, FlutterIntegrationDriver, FlutterOptions
from appium.drivers.flutter_integration.extensions.flutter_commands import FlutterCommand
from appium.drivers.flutter_integration.extensions.flutter_finder import FlutterFinder
from appium.drivers.flutter_integration.extensions.scroll_directions import ScrollDirection
from appium.drivers.uiautomator2 import UiAutomator2Driver
from appium.drivers.xcuitest import XCUITestDriver


def session() -> None:
    # --8<-- [start:session]
    # the capabilities of the underlying Android or iOS driver go through load_capabilities
    options = FlutterOptions().load_capabilities(
        {'platformName': 'Android', 'appium:deviceName': 'Android Emulator', 'appium:app': '/path/to/flutter-app.apk'}
    )
    options.flutter_system_port = 9999
    driver = FlutterIntegrationDriver('http://127.0.0.1:4723', options=options)
    try:
        driver.find_element(FlutterBy.FLUTTER_INTEGRATION_KEY, 'counter')
    finally:
        driver.quit()
    # --8<-- [end:session]


def locators(driver: FlutterIntegrationDriver) -> None:
    # --8<-- [start:locators]
    driver.find_element(FlutterBy.FLUTTER_INTEGRATION_KEY, 'counter')
    driver.find_element(FlutterBy.FLUTTER_INTEGRATION_TEXT, 'Increment')
    driver.find_element(FlutterBy.FLUTTER_INTEGRATION_TEXT_CONTAINING, 'Incre')
    driver.find_element(FlutterBy.FLUTTER_INTEGRATION_TYPE, 'FloatingActionButton')
    driver.find_element(FlutterBy.FLUTTER_INTEGRATION_SEMANTICS_LABEL, 'Increment')
    # --8<-- [end:locators]


def commands(driver: FlutterIntegrationDriver) -> None:
    # --8<-- [start:commands]
    command = FlutterCommand(driver)
    button = command.scroll_till_visible(FlutterFinder.by_text('Increment'), ScrollDirection.DOWN)
    command.wait_for_visible(FlutterFinder.by_key('counter'), timeout=10)
    command.perform_double_click(button)
    # --8<-- [end:commands]


def native(driver: FlutterIntegrationDriver) -> None:
    # --8<-- [start:native]
    android = driver.unwrap(UiAutomator2Driver)
    android.install_app('/path/to/app.apk')

    ios = driver.unwrap(XCUITestDriver)
    ios.get_clipboard_text()
    # --8<-- [end:native]
