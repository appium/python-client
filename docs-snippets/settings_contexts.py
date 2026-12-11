"""Samples of docs/concepts/settings-and-contexts.md; each section is included into the page."""

from appium.drivers.uiautomator2 import UiAutomator2Driver


def settings(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:settings]
    print(driver.get_settings())  # every setting of the session with its value
    driver.update_settings({'waitForIdleTimeout': 100, 'allowInvisibleElements': True})  # only the ones you give change
    # --8<-- [end:settings]


def contexts(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:contexts]
    print(driver.contexts)  # ['NATIVE_APP', 'WEBVIEW_com.example.app']
    print(driver.current_context)  # 'NATIVE_APP'

    webview = next(name for name in driver.contexts if name.startswith('WEBVIEW'))
    driver.switch_to.context(webview)
    # the commands now go to the web page: use the W3C locators
    driver.switch_to.context('NATIVE_APP')  # None switches to the native context as well
    # --8<-- [end:contexts]
