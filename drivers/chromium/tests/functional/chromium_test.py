import os
import sys

import pytest

from appium.drivers.chromium import ChromiumDriver, ChromiumOptions
from appium.webdriver.common.appiumby import AppiumBy
from appium_testkit.constants import SERVER_URL_BASE

# reason: green path of the Chromium driver (session, navigate, find, read) in a headless Chrome
pytestmark = [pytest.mark.functional, pytest.mark.green_path]

PAGE = 'data:text/html,<title>Chromium</title><h1 id="hello">Hello Chromium</h1>'


@pytest.fixture
def driver():
    options = ChromiumOptions()
    options.browser_name = 'chrome'
    options.platform_name = {'darwin': 'mac', 'win32': 'windows'}.get(sys.platform, 'linux')
    options.autodownload_enabled = True  # fetches the chromedriver that matches the browser
    options.chrome_options = {'args': ['--headless=new', '--no-sandbox', '--disable-dev-shm-usage']}
    if binary := os.getenv('CHROME_BIN'):  # when Chrome is not at its default location
        options.chrome_options['binary'] = binary
    driver = ChromiumDriver(SERVER_URL_BASE, options=options)
    yield driver
    driver.quit()


def test_open_a_page_and_read_an_element(driver):
    driver.get(PAGE)

    assert driver.title == 'Chromium'
    assert driver.find_element(AppiumBy.CSS_SELECTOR, '#hello').text == 'Hello Chromium'
