"""Samples of docs/drivers/safari.md; each section is included into the page."""

from appium.drivers.safari import SafariDriver, SafariOptions
from appium.webdriver.common.appiumby import AppiumBy


def desktop() -> None:
    # --8<-- [start:session]
    options = SafariOptions()
    options.platform_name = 'mac'
    driver = SafariDriver('http://127.0.0.1:4723', options=options)
    try:
        driver.get('https://appium.io')
        print(driver.title)
        driver.find_element(AppiumBy.CSS_SELECTOR, 'h1')
    finally:
        driver.quit()
    # --8<-- [end:session]


def simulator() -> None:
    # --8<-- [start:simulator]
    options = SafariOptions()  # platformName is iOS by default
    options.platform_version = '18.5'
    options.device_name = 'iPhone 16'
    options.use_simulator = True
    driver = SafariDriver('http://127.0.0.1:4723', options=options)
    # --8<-- [end:simulator]
    driver.quit()


def recording(driver: SafariDriver) -> None:
    # --8<-- [start:recording]
    driver.start_recording_screen()
    video = driver.stop_recording_screen()  # Base64
    # --8<-- [end:recording]
    print(video)
