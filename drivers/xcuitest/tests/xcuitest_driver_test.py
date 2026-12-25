import importlib
import json

import httpretty
import pytest

from appium.drivers.xcuitest import XCUITestBy, XCUITestDriver, XCUITestOptions
from appium.drivers.xcuitest.extensions.applications import Applications
from appium.drivers.xcuitest.extensions.hw_actions import HardwareActions
from appium.drivers.xcuitest.extensions.keyboard import Keyboard
from appium.drivers.xcuitest.extensions.location import Location
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE
from appium_testkit.mock_server import appium_command, get_httpretty_request_body

SESSION = '/session/1234567890'


def _driver(options: XCUITestOptions | None = None) -> XCUITestDriver:
    httpretty.register_uri(
        httpretty.POST,
        appium_command('/session'),
        body=json.dumps({'sessionId': '1234567890', 'capabilities': {'platformName': 'iOS'}}),
    )
    return XCUITestDriver(SERVER_URL_BASE, options=options or XCUITestOptions())


def _body() -> dict:
    return get_httpretty_request_body(httpretty.last_request())


class TestXCUITestDriver:
    @httpretty.activate
    def test_default_session_capabilities(self):
        driver = _driver()

        assert isinstance(driver, WebDriver)
        assert isinstance(driver, Applications)
        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps == {'platformName': 'iOS', 'appium:automationName': 'XCUITest'}

    @httpretty.activate
    def test_xcuitest_specific_capabilities(self):
        options = XCUITestOptions()
        options.use_new_wda = True
        options.wda_local_port = 8101
        options.permissions = {'com.example': {'camera': 'yes'}}
        options.bundle_id = 'com.apple.Preferences'
        _driver(options)

        caps = get_httpretty_request_body(httpretty.latest_requests()[0])['capabilities']['alwaysMatch']
        assert caps['appium:useNewWDA'] is True
        assert caps['appium:wdaLocalPort'] == 8101
        assert caps['appium:bundleId'] == 'com.apple.Preferences'

    @httpretty.activate
    def test_press_button_wire(self):
        driver = _driver()
        httpretty.register_uri(httpretty.POST, appium_command(f'{SESSION}/execute/sync'), body='{"value": null}')

        driver.press_button('home')
        assert _body() == {'script': 'mobile: pressButton', 'args': [{'name': 'home'}]}

    @httpretty.activate
    def test_touch_id_wire(self):
        driver = _driver()
        httpretty.register_uri(httpretty.POST, appium_command(f'{SESSION}/execute/sync'), body='{"value": null}')

        driver.touch_id(True)
        assert _body() == {'script': 'mobile: sendBiometricMatch', 'args': [{'type': 'touchId', 'match': True}]}

    @httpretty.activate
    def test_screen_recording_wire(self):
        driver = _driver()
        httpretty.register_uri(
            httpretty.POST, appium_command(f'{SESSION}/appium/start_recording_screen'), body='{"value": null}'
        )
        driver.start_recording_screen(videoQuality='low')

        assert _body() == {'options': {'videoQuality': 'low'}}

    @pytest.mark.parametrize(
        'mixin,name',
        [(Keyboard, 'press_keycode'), (HardwareActions, 'finger_print'), (Location, 'toggle_location_services')],
    )
    def test_extensions_have_no_android_only_commands(self, mixin, name):
        assert not hasattr(mixin, name)

    def test_xcuitest_locators(self):
        assert issubclass(XCUITestBy, AppiumBy)
        assert XCUITestBy.IOS_PREDICATE == '-ios predicate string'
        assert XCUITestBy.IOS_CLASS_CHAIN == '-ios class chain'

    @pytest.mark.parametrize(
        'name',
        [
            'app_install_strategy',
            'include_device_caps_to_session_info',
            'launch_with_idb',
            'calendar_access_authorized',
            'simple_is_visible_check',
            'use_simple_build_test',
            'wait_for_quiescence',
            'webkit_response_timeout',
        ],
    )
    def test_dead_capabilities_are_not_offered(self, name):
        assert not hasattr(XCUITestOptions(), name)

    def test_safari_socket_chunk_size_is_deprecated(self):
        options = XCUITestOptions()
        with pytest.warns(DeprecationWarning):
            options.safari_socket_chunk_size = 8192
        assert options.to_capabilities()['appium:safariSocketChunkSize'] == 8192

    @pytest.mark.parametrize('module', ['appium.options.ios', 'appium.options.ios.xcuitest'])
    def test_old_options_location_is_gone(self, module):
        with pytest.raises(ModuleNotFoundError):
            importlib.import_module(module)
