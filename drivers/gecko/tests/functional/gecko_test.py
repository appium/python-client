import os
import sys

import pytest

from appium.drivers.gecko import GeckoDriver, GeckoOptions
from appium.webdriver.common.appiumby import AppiumBy
from appium_testkit.constants import SERVER_URL_BASE

# reason: green path of the Gecko driver (session, navigate, find, read) in a headless Firefox
pytestmark = [pytest.mark.functional, pytest.mark.green_path]

PAGE = 'data:text/html,<title>Gecko</title><h1 id="hello">Hello Gecko</h1>'


@pytest.fixture
def driver():
    options = GeckoOptions()
    options.platform_name = {'darwin': 'Mac', 'win32': 'Windows'}.get(sys.platform, 'Linux')
    options.firefox_options = {'args': ['-headless']}
    if binary := os.getenv('FIREFOX_BINARY'):  # when Firefox is not on the PATH
        options.firefox_options['binary'] = binary
    driver = GeckoDriver(SERVER_URL_BASE, options=options)
    yield driver
    driver.quit()


def test_open_a_page_and_read_an_element(driver):
    driver.get(PAGE)

    assert driver.title == 'Gecko'
    assert driver.find_element(AppiumBy.CSS_SELECTOR, '#hello').text == 'Hello Gecko'
