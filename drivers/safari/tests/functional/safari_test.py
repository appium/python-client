import pytest

from appium.drivers.safari import SafariDriver, SafariOptions
from appium.webdriver.common.appiumby import AppiumBy
from appium_testkit.constants import SERVER_URL_BASE

# reason: green path of the Safari driver (session, navigate, find, read) in desktop Safari
pytestmark = [pytest.mark.functional, pytest.mark.green_path]

PAGE = 'data:text/html,<title>Safari</title><h1 id="hello">Hello Safari</h1>'


@pytest.fixture
def driver():
    options = SafariOptions()
    options.platform_name = 'mac'
    options.browser_name = 'safari'
    driver = SafariDriver(SERVER_URL_BASE, options=options)
    yield driver
    driver.quit()


def test_open_a_page_and_read_an_element(driver):
    driver.get(PAGE)

    assert driver.title == 'Safari'
    assert driver.find_element(AppiumBy.CSS_SELECTOR, '#hello').text == 'Hello Safari'
