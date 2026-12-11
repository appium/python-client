"""Wire and behavior tests of the base-driver commands that no other test file names."""

import json

import httpretty
import pytest

from appium.options.common import AppiumOptions
from appium.webdriver.client_config import AppiumClientConfig
from appium.webdriver.locator_converter import AppiumLocatorConverter
from appium.webdriver.webdriver import ExtensionBase, WebDriver
from appium.webdriver.webelement import WebElement
from appium_testkit.mock_server import SESSION_ID, appium_command, generic_w3c_driver, mock_session
from appium_testkit.wire import assert_last_wire, last_wire


def _get(path: str, value) -> None:
    httpretty.register_uri(httpretty.GET, appium_command(f'/session/{SESSION_ID}{path}'), body=json.dumps({'value': value}))


@httpretty.activate
def test_current_context_wire():
    driver = generic_w3c_driver()
    _get('/context', 'NATIVE_APP')

    assert driver.current_context == 'NATIVE_APP'
    assert_last_wire('GET', '/session/$sessionId/context')


@httpretty.activate
def test_log_types_wire():
    driver = generic_w3c_driver()
    _get('/se/log/types', ['logcat'])

    assert driver.log_types == ['logcat']
    assert_last_wire('GET', '/session/$sessionId/se/log/types')


@httpretty.activate
def test_get_settings_wire():
    driver = generic_w3c_driver()
    _get('/appium/settings', {'ignoreUnimportantViews': False})

    assert driver.get_settings() == {'ignoreUnimportantViews': False}
    assert_last_wire('GET', '/session/$sessionId/appium/settings')


@httpretty.activate
def test_get_status_wire():
    driver = generic_w3c_driver()
    httpretty.register_uri(httpretty.GET, appium_command('/status'), body='{"value": {"ready": true}}')

    assert driver.get_status() == {'ready': True}
    assert_last_wire('GET', '/status')


@httpretty.activate
def test_is_displayed_wire():
    driver = generic_w3c_driver()
    element = WebElement(driver, 'el-1')
    httpretty.register_uri(
        httpretty.GET, appium_command(f'/session/{SESSION_ID}/element/el-1/displayed'), body='{"value": true}'
    )

    assert element.is_displayed() is True
    assert_last_wire('GET', '/session/$sessionId/element/el-1/displayed')


@httpretty.activate
def test_start_session_sends_the_w3c_capabilities_and_keeps_the_session_id():
    driver = generic_w3c_driver()
    httpretty.register_uri(
        httpretty.POST,
        appium_command('/session'),
        body=json.dumps({'value': {'sessionId': 'second', 'capabilities': {'platformName': 'Mock'}}}),
    )

    driver.start_session(AppiumOptions().set_capability('platformName', 'Mock').set_capability('app', 'a.apk'))

    method, path, body = last_wire()
    assert (method, path) == ('POST', '/session')
    assert body['capabilities'] == {'firstMatch': [{}], 'alwaysMatch': {'platformName': 'Mock', 'appium:app': 'a.apk'}}
    assert driver.session_id == 'second'
    assert driver.caps == {'platformName': 'Mock'}


@httpretty.activate
def test_start_session_wraps_plain_capabilities_and_rejects_other_types():
    driver = generic_w3c_driver()
    httpretty.register_uri(
        httpretty.POST, appium_command('/session'), body=json.dumps({'value': {'sessionId': 's', 'capabilities': {}}})
    )

    driver.start_session({'platformName': 'Mock', 'deviceName': 'dev'})
    assert last_wire()[2]['capabilities'] == {
        'firstMatch': [{}],
        'alwaysMatch': {'platformName': 'Mock', 'appium:deviceName': 'dev'},
    }
    with pytest.raises(Exception, match='Capabilities must be a dictionary or AppiumOptions'):
        driver.start_session('not capabilities')  # type: ignore[arg-type]


@httpretty.activate
def test_create_web_element_gives_an_appium_element_of_this_driver():
    driver = generic_w3c_driver()

    element = driver.create_web_element('el-1')

    assert isinstance(element, WebElement)
    assert element.id == 'el-1'
    assert element.parent is driver


def test_locator_converter_keeps_every_strategy_as_is():
    converter = AppiumLocatorConverter()

    assert converter.convert('id', 'x') == ('id', 'x')
    assert converter.convert('css selector', '#x') == ('css selector', '#x')
    assert converter.convert('-my strategy', 'x') == ('-my strategy', 'x')


def test_extension_base_requires_a_method_name_and_a_route():
    extension = ExtensionBase(lambda name, params: {'value': (name, params)})

    with pytest.raises(NotImplementedError):
        extension.method_name()


@httpretty.activate
def test_an_extension_sends_its_method_name_as_the_command():
    class Custom(ExtensionBase):
        def method_name(self):
            return 'custom'

        def custom(self, arg):
            return self.execute({'arg': arg})['value']

        def add_command(self):
            return 'POST', '/session/$sessionId/custom'

    driver = mock_session(WebDriver, AppiumOptions(), extensions=[Custom])
    httpretty.register_uri(httpretty.POST, appium_command(f'/session/{SESSION_ID}/custom'), body='{"value": 7}')

    assert driver.custom(1) == 7
    assert_last_wire('POST', '/session/$sessionId/custom', {'arg': 1})


def test_direct_connection_is_off_by_default_and_follows_the_setting():
    assert AppiumClientConfig('http://127.0.0.1:4723').direct_connection is False
    assert AppiumClientConfig('http://127.0.0.1:4723', direct_connection=True).direct_connection is True
