"""Samples of docs/drivers/gecko.md; each section is included into the page."""

from appium.drivers.gecko import GeckoDriver, GeckoOptions
from appium.webdriver.common.appiumby import AppiumBy


def session() -> None:
    # --8<-- [start:session]
    options = GeckoOptions()
    options.platform_name = 'Linux'  # Mac, Windows or Android as well
    options.firefox_options = {'args': ['-headless']}
    driver = GeckoDriver('http://127.0.0.1:4723', options=options)
    try:
        driver.get('https://appium.io')
        print(driver.title)
        driver.find_element(AppiumBy.CSS_SELECTOR, 'h1')
    finally:
        driver.quit()
    # --8<-- [end:session]
