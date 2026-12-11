import httpretty
import pytest

from appium.webdriver.webdriver import WebDriver
from appium_testkit.mock_server import SESSION_ID, appium_command, generic_w3c_driver, mock_session
from appium_testkit.wire import assert_last_wire, last_wire


@httpretty.activate
def test_mock_session_starts_a_session_with_the_given_capabilities():
    driver = mock_session(capabilities={'platformName': 'Mock'})

    assert isinstance(driver, WebDriver)
    assert driver.session_id == SESSION_ID
    assert driver.capabilities == {'platformName': 'Mock'}


@httpretty.activate
def test_mock_session_instantiates_the_given_driver_class():
    class MyDriver(WebDriver):
        pass

    assert isinstance(mock_session(MyDriver), MyDriver)


@httpretty.activate
def test_assert_last_wire_checks_method_path_and_body():
    driver = generic_w3c_driver()
    httpretty.register_uri(httpretty.POST, appium_command(f'/session/{SESSION_ID}/url'), body='{"value": null}')
    driver.get('http://example.com')

    assert last_wire() == ('POST', f'/session/{SESSION_ID}/url', {'url': 'http://example.com'})
    assert_last_wire('POST', '/session/$sessionId/url', {'url': 'http://example.com'})
    with pytest.raises(AssertionError):
        assert_last_wire('GET', '/session/$sessionId/url')
