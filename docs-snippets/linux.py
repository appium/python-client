"""Samples of docs/drivers/linux.md; each section is included into the page."""

import base64

from appium.drivers.linux import LinuxBy, LinuxDriver, LinuxOptions
from appium.webdriver.common.appiumby import AppiumBy


def session() -> None:
    # --8<-- [start:session]
    options = LinuxOptions()
    options.app_path = 'gnome-calculator'
    driver = LinuxDriver('http://127.0.0.1:4723', options=options)
    try:
        driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'calc_7_button').click()
    finally:
        driver.quit()
    # --8<-- [end:session]


def locators(driver: LinuxDriver) -> None:
    # --8<-- [start:locators]
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'calc_7_button')
    driver.find_element(AppiumBy.NAME, '7')
    driver.find_element(LinuxBy.LINUX_PREDICATE, "role == 'button' AND name BEGINSWITH 'Sub'")
    driver.find_element(LinuxBy.LINUX_CLASS_CHAIN, '**/button[`name == "7"`]')
    # --8<-- [end:locators]


def commands(driver: LinuxDriver) -> None:
    # --8<-- [start:commands]
    driver.execute_script('linux: launchApp', {'appPath': 'gnome-text-editor'})
    driver.execute_script('linux: setClipboard', {'content': base64.b64encode(b'hello').decode()})
    state = driver.execute_script('linux: queryAppState')
    print(state['windows'])
    # --8<-- [end:commands]
