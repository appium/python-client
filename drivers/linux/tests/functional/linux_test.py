import pytest

from appium.drivers.linux import LinuxBy, LinuxDriver, LinuxOptions
from appium.drivers.linux.extensions.applicationstate import ApplicationState
from appium_testkit.constants import SERVER_URL_BASE

# reason: green path of the Linux driver (session on GNOME Calculator, find by predicate, click, page source, app commands)
# It needs an AT-SPI bus and a display for the server, see the linux_test job.
pytestmark = [pytest.mark.functional, pytest.mark.green_path]


@pytest.fixture
def driver():
    options = LinuxOptions()
    options.app_path = 'gnome-calculator'
    driver = LinuxDriver(SERVER_URL_BASE, options=options)
    driver.implicitly_wait(10)
    yield driver
    driver.quit()


def test_click_and_page_source(driver):
    driver.find_element(LinuxBy.LINUX_PREDICATE, "role == 'button' AND name == '7'").click()

    assert driver.page_source.startswith('<?xml')


def test_application_commands(driver):
    assert any(app['name'] == 'gnome-calculator' for app in driver.list_applications())
    assert driver.query_app_state()['state'] != ApplicationState.NOT_RUNNING

    assert driver.terminate_app()
    assert driver.query_app_state('gnome-calculator')['state'] == ApplicationState.NOT_RUNNING

    assert driver.launch_app('gnome-calculator')
