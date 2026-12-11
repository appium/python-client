"""Samples of docs/drivers/wincore.md; each section is included into the page."""

from appium.drivers.wincore import WincoreBy, WincoreDriver, WincoreOptions
from appium.webdriver.common.appiumby import AppiumBy


def session() -> None:
    # --8<-- [start:session]
    options = WincoreOptions()
    options.app = 'Microsoft.WindowsCalculator_8wekyb3d8bbwe!App'
    driver = WincoreDriver('http://127.0.0.1:4723', options=options)
    try:
        driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'num1Button').click()
    finally:
        driver.quit()
    # --8<-- [end:session]


def locators(driver: WincoreDriver) -> None:
    # --8<-- [start:locators]
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'num1Button')
    driver.find_element(AppiumBy.NAME, 'One')
    driver.find_element(WincoreBy.WINDOWS_UI_AUTOMATION, "new PropertyCondition(AutomationElement.NameProperty, 'One')")
    # --8<-- [end:locators]
