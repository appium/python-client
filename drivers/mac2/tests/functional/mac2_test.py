from datetime import timedelta

import pytest

from appium.drivers.mac2 import Mac2Driver, Mac2Options
from appium_testkit.constants import SERVER_URL_BASE

# reason: green path of the Mac2 driver (session on Finder, page source, screenshot, quit)
# It needs the Accessibility permission for Xcode Helper (.github/actions/mac2-permissions).
pytestmark = [pytest.mark.functional, pytest.mark.green_path]


@pytest.fixture
def driver():
    options = Mac2Options()
    options.server_startup_timeout = timedelta(minutes=10)  # the first session builds WebDriverAgentMac
    driver = Mac2Driver(SERVER_URL_BASE, options=options)
    yield driver
    driver.quit()


def test_page_source_and_screenshot(driver):
    assert driver.page_source.startswith('<?xml')
    assert driver.get_screenshot_as_base64().startswith('iVBOR')
