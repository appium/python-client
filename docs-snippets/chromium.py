"""Samples of docs/drivers/chromium.md; each section is included into the page."""

from appium.drivers.chromium import ChromiumDriver, ChromiumOptions
from appium.webdriver.common.appiumby import AppiumBy


def session() -> None:
    # --8<-- [start:session]
    options = ChromiumOptions()
    options.browser_name = 'chrome'  # msedge for Microsoft Edge
    options.platform_name = 'linux'
    options.autodownload_enabled = True  # fetches the chromedriver that matches the browser
    options.chrome_options = {'args': ['--headless=new']}
    driver = ChromiumDriver('http://127.0.0.1:4723', options=options)
    try:
        driver.get('https://appium.io')
        print(driver.title)
        driver.find_element(AppiumBy.CSS_SELECTOR, 'h1')
    finally:
        driver.quit()
    # --8<-- [end:session]
