"""Samples of docs/plugins/flutter.md; each section is included into the page."""

from appium.drivers.uiautomator2 import UiAutomator2Driver, UiAutomator2Options
from appium.plugins.flutter import FlutterConfig, FlutterContext, FlutterFinder, FlutterMixin, FlutterOption, FlutterPlugin


def session() -> None:
    # --8<-- [start:session]
    class FlutterAndroidOptions(UiAutomator2Options, FlutterOption):
        pass

    options = FlutterAndroidOptions().load_capabilities({'appium:app': '/path/to/app-debug.apk'})
    options.flutter = True  # or FlutterConfig(vm_service_port=8283)
    driver = UiAutomator2Driver('http://127.0.0.1:4723', options=options)
    try:
        print(driver.current_context)  # FLUTTER
    finally:
        driver.quit()
    # --8<-- [end:session]


def config() -> None:
    # --8<-- [start:config]
    options = UiAutomator2Options()
    options.set_capability('appium:flutter', FlutterConfig(vm_service_port=8283, connect_timeout=30000).to_dict())
    # --8<-- [end:config]


def commands(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:commands]
    flutter = FlutterPlugin(driver)
    find = FlutterFinder()

    increment = find.by_value_key('increment')
    flutter.wait_for(increment, 10000)
    flutter.element(increment).click()  # the finder is the id of the element
    print(flutter.element(find.by_value_key('count')).text)

    flutter.scroll_until_visible(
        find.by_value_key('list'),
        find.by_text('Item 15'),
        dyScroll=-200,
        durationMilliseconds=200,
        waitTimeoutMilliseconds=20000,
    )
    # --8<-- [end:commands]


def contexts(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:contexts]
    driver.switch_to.context(FlutterContext.NATIVE_APP)  # native commands of the host driver
    driver.switch_to.context(FlutterContext.FLUTTER)
    # --8<-- [end:contexts]


def mixin() -> None:
    # --8<-- [start:mixin]
    class FlutterDriver(UiAutomator2Driver, FlutterMixin):
        pass

    options = UiAutomator2Options().set_capability('appium:flutter', True)
    driver = FlutterDriver('http://127.0.0.1:4723', options=options)
    driver.check_health()
    # --8<-- [end:mixin]
