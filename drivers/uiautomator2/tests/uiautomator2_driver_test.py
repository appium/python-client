import importlib
import json

import httpretty
import pytest

from appium.drivers.uiautomator2 import UiAutomator2By, UiAutomator2Driver, UiAutomator2Options
from appium.drivers.uiautomator2.extensions.activities import Activities
from appium.drivers.uiautomator2.extensions.hw_actions import HardwareActions
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE
from appium_testkit.mock_server import appium_command, get_httpretty_request_body

SESSION = '/session/1234567890'


def _driver(options: UiAutomator2Options | None = None) -> UiAutomator2Driver:
    httpretty.register_uri(
        httpretty.POST,
        appium_command('/session'),
        body=json.dumps({'sessionId': '1234567890', 'capabilities': {'platformName': 'Android'}}),
    )
    return UiAutomator2Driver(SERVER_URL_BASE, options=options or UiAutomator2Options())


def _script_request() -> dict:
    return get_httpretty_request_body(httpretty.last_request())


class TestUiAutomator2Driver:
    @httpretty.activate
    def test_default_session_capabilities(self):
        driver = _driver()

        assert isinstance(driver, WebDriver)
        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps == {'platformName': 'Android', 'appium:automationName': 'UIAutomator2'}

    @httpretty.activate
    def test_uiautomator2_specific_capabilities(self):
        options = UiAutomator2Options()
        options.uiautomator2_server_launch_timeout = 60000
        options.mjpeg_server_port = 7810
        options.disable_window_animation = True
        options.app_package = 'io.appium.android.apis'
        _driver(options)

        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps['appium:uiautomator2ServerLaunchTimeout'] == 60000
        assert caps['appium:mjpegServerPort'] == 7810
        assert caps['appium:disableWindowAnimation'] is True
        assert caps['appium:appPackage'] == 'io.appium.android.apis'

    @httpretty.activate
    def test_driver_carries_its_own_android_mixins(self):
        driver = _driver()

        assert isinstance(driver, Activities)

    @httpretty.activate
    def test_current_activity_wire(self):
        driver = _driver()
        httpretty.register_uri(httpretty.POST, appium_command(f'{SESSION}/execute/sync'), body='{"value": ".MainActivity"}')

        assert driver.current_activity == '.MainActivity'
        assert _script_request() == {'script': 'mobile: getCurrentActivity', 'args': []}

    @httpretty.activate
    def test_screen_recording_wire(self):
        driver = _driver()
        httpretty.register_uri(
            httpretty.POST, appium_command(f'{SESSION}/appium/start_recording_screen'), body='{"value": null}'
        )
        driver.start_recording_screen(timeLimit=5)

        assert _script_request() == {'options': {'timeLimit': 5}}

    @httpretty.activate
    def test_location_commands_are_registered(self):
        driver = _driver()
        httpretty.register_uri(httpretty.GET, appium_command(f'{SESSION}/location'), body='{"value": {"latitude": 1}}')

        with pytest.warns(DeprecationWarning):
            assert driver.location == {'latitude': 1}

    def test_uiautomator2_locators(self):
        assert issubclass(UiAutomator2By, AppiumBy)
        assert UiAutomator2By.ANDROID_PREDICATE == '-android predicate string'
        assert UiAutomator2By.ANDROID_CLASS_CHAIN == '-android class chain'

    def test_dead_capabilities_are_not_offered(self):
        options = UiAutomator2Options()
        assert not hasattr(options, 'skip_log_capture')

    @httpretty.activate
    def test_open_notifications_wire(self):
        driver = _driver()
        httpretty.register_uri(httpretty.POST, appium_command(f'{SESSION}/execute/sync'), body='{"value": null}')

        driver.open_notifications()
        assert _script_request() == {'script': 'mobile: openNotifications', 'args': []}

    @httpretty.activate
    def test_battery_info_wire(self):
        driver = _driver()
        httpretty.register_uri(
            httpretty.POST, appium_command(f'{SESSION}/execute/sync'), body='{"value": {"level": 0.5, "state": 2}}'
        )

        assert driver.battery_info == {'level': 0.5, 'state': 2}
        assert _script_request() == {'script': 'mobile: batteryInfo', 'args': []}

    def test_extensions_have_no_ios_only_commands(self):
        assert not hasattr(HardwareActions, 'touch_id')
        assert not hasattr(HardwareActions, 'toggle_touch_id_enrollment')

    def test_remote_adb_host_is_deprecated(self):
        options = UiAutomator2Options()
        with pytest.warns(DeprecationWarning):
            options.remote_adb_host = 'adb.example.com'
        assert options.to_capabilities()['appium:remoteAdbHost'] == 'adb.example.com'

    @pytest.mark.parametrize('module', ['appium.options.android', 'appium.options.android.uiautomator2'])
    def test_old_options_location_is_gone(self, module):
        with pytest.raises(ModuleNotFoundError):
            importlib.import_module(module)
