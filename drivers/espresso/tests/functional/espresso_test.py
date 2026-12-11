from collections.abc import Generator

import pytest

from appium.drivers.espresso import EspressoDriver, EspressoOptions
from appium.webdriver.client_config import AppiumClientConfig
from appium.webdriver.common.appiumby import AppiumBy
from appium_testkit.constants import ANDROID_APIDEMOS_APK_URL, SERVER_URL_BASE

# reason: green path of the Espresso driver (session on ApiDemos, page source, find, screenshot)
pytestmark = [pytest.mark.functional, pytest.mark.green_path]


@pytest.fixture
def driver() -> Generator[EspressoDriver, None, None]:
    options = EspressoOptions()
    options.device_name = 'Android Emulator'
    options.app = ANDROID_APIDEMOS_APK_URL
    options.espresso_server_launch_timeout = 300000  # the first session builds the Espresso server
    client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE)
    client_config.timeout = 600
    driver = EspressoDriver(SERVER_URL_BASE, options=options, client_config=client_config)
    yield driver
    driver.quit()


def test_page_source_find_and_screenshot(driver: EspressoDriver) -> None:
    assert 'android.widget' in driver.page_source
    assert driver.find_elements(AppiumBy.CLASS_NAME, 'android.widget.TextView')
    assert driver.get_screenshot_as_base64().startswith('iVBOR')
