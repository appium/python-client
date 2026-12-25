import importlib
import json

import httpretty
import pytest

from appium.drivers.espresso import EspressoBy, EspressoDriver, EspressoOptions
from appium.drivers.espresso.extensions.activities import Activities
from appium.drivers.espresso.extensions.hw_actions import HardwareActions
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE
from appium_testkit.mock_server import appium_command, get_httpretty_request_body

SESSION = '/session/1234567890'


def _driver(options: EspressoOptions | None = None) -> EspressoDriver:
    httpretty.register_uri(
        httpretty.POST,
        appium_command('/session'),
        body=json.dumps({'sessionId': '1234567890', 'capabilities': {'platformName': 'Android'}}),
    )
    return EspressoDriver(SERVER_URL_BASE, options=options or EspressoOptions())


def _script_request() -> dict:
    return get_httpretty_request_body(httpretty.last_request())


class TestEspressoDriver:
    @httpretty.activate
    def test_default_session_capabilities(self):
        driver = _driver()

        assert isinstance(driver, WebDriver)
        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps == {'platformName': 'Android', 'appium:automationName': 'Espresso'}

    @httpretty.activate
    def test_espresso_specific_capabilities(self):
        options = EspressoOptions()
        options.force_espresso_rebuild = True
        options.espresso_server_launch_timeout = 60000
        options.app_package = 'io.appium.espressodriver.test'
        options.skip_server_installation = True
        options.disable_window_animation = True
        _driver(options)

        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps['appium:forceEspressoRebuild'] is True
        assert caps['appium:espressoServerLaunchTimeout'] == 60000
        assert caps['appium:appPackage'] == 'io.appium.espressodriver.test'
        assert caps['appium:skipServerInstallation'] is True
        assert caps['appium:disableWindowAnimation'] is True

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

    def test_espresso_locators(self):
        assert issubclass(EspressoBy, AppiumBy)
        assert EspressoBy.ANDROID_VIEW_MATCHER == '-android viewmatcher'
        assert EspressoBy.ANDROID_VIEWTAG == '-android viewtag'
        assert EspressoBy.ANDROID_DATA_MATCHER == '-android datamatcher'
        assert EspressoBy.ANDROID_TEXT == 'text'

    def test_uia2_only_capabilities_are_not_offered(self):
        options = EspressoOptions()
        assert not hasattr(options, 'mjpeg_screenshot_url')
        assert not hasattr(options, 'skip_log_capture')

    def test_extensions_have_no_ios_only_commands(self):
        assert not hasattr(HardwareActions, 'touch_id')
        assert not hasattr(HardwareActions, 'toggle_touch_id_enrollment')

    def test_remote_adb_host_is_deprecated(self):
        options = EspressoOptions()
        with pytest.warns(DeprecationWarning):
            options.remote_adb_host = 'adb.example.com'
        assert options.to_capabilities()['appium:remoteAdbHost'] == 'adb.example.com'

    @pytest.mark.parametrize('module', ['appium.options.android.espresso', 'appium.options.android.espresso.base'])
    def test_old_options_location_is_gone(self, module):
        with pytest.raises(ModuleNotFoundError):
            importlib.import_module(module)
