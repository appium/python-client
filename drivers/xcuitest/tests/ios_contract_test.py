"""Wire contract of the XCUITest commands: the script and arguments of every `mobile:` command, and the routes of the rest."""

import base64

import httpretty
import pytest

from appium_testkit.mobile_contract import Case, run_case
from appium_testkit.mock_server import SESSION_ID, appium_command
from appium_testkit.wire import assert_last_wire
from drivers.xcuitest.tests.helper import ios_w3c_driver

_HI = base64.b64encode(b'hi').decode()

CASES = [
    Case(
        'set_clipboard',
        lambda d: d.set_clipboard(b'hi', 'plaintext', 'lbl'),
        'mobile: setClipboard',
        [{'content': _HI, 'contentType': 'plaintext', 'label': 'lbl'}],
        check_result=False,
    ),
    Case('get_clipboard', lambda d: d.get_clipboard(), 'mobile: getClipboard', [{'contentType': 'plaintext'}], _HI, b'hi'),
    Case(
        'get_clipboard_text',
        lambda d: d.get_clipboard_text(),
        'mobile: getClipboard',
        [{'contentType': 'plaintext'}],
        _HI,
        'hi',
    ),
    Case(
        'device_time',
        lambda d: d.device_time,
        'mobile: getDeviceTime',
        [],
        '2019-01-05T14:46:44+09:00',
        '2019-01-05T14:46:44+09:00',
    ),
    Case(
        'get_device_time',
        lambda d: d.get_device_time('YYYY-MM-DD'),
        'mobile: getDeviceTime',
        [{'format': 'YYYY-MM-DD'}],
        '2019-01-08',
        '2019-01-08',
    ),
    Case('lock', lambda d: d.lock(5), 'mobile: lock', [{'seconds': 5}], check_result=False),
    Case('is_locked', lambda d: d.is_locked(), 'mobile: isLocked', [], True, True),
    Case('shake', lambda d: d.shake(), 'mobile: shake', check_result=False),
    Case('pull_file', lambda d: d.pull_file('/a/b'), 'mobile: pullFile', [{'remotePath': '/a/b'}], 'ZGF0YQ==', 'ZGF0YQ=='),
    Case('pull_folder', lambda d: d.pull_folder('/a'), 'mobile: pullFolder', [{'remotePath': '/a'}], 'ZGF0YQ==', 'ZGF0YQ=='),
    Case(
        'push_file',
        lambda d: d.push_file('/a/b', base64data='ZGF0YQ=='),
        'mobile: pushFile',
        [{'remotePath': '/a/b', 'payload': 'ZGF0YQ=='}],
        check_result=False,
    ),
]


@pytest.mark.parametrize('case', CASES, ids=lambda c: c.id)
@httpretty.activate
def test_mobile_command_on_the_wire(case):
    run_case(ios_w3c_driver(), case)


@httpretty.activate
def test_location_routes():
    driver = ios_w3c_driver()
    httpretty.register_uri(
        httpretty.GET,
        appium_command(f'/session/{SESSION_ID}/location'),
        body='{"value": {"latitude": 11.1, "longitude": 22.2}}',
    )
    httpretty.register_uri(httpretty.POST, appium_command(f'/session/{SESSION_ID}/location'), body='{"value": null}')

    assert driver.location == {'latitude': 11.1, 'longitude': 22.2}
    assert_last_wire('GET', '/session/$sessionId/location')
    with pytest.deprecated_call():
        driver.set_location(11.1, 22.2)
    assert_last_wire('POST', '/session/$sessionId/location', {'location': {'latitude': 11.1, 'longitude': 22.2}})


@httpretty.activate
def test_stop_recording_screen_route():
    driver = ios_w3c_driver()
    httpretty.register_uri(
        httpretty.POST, appium_command(f'/session/{SESSION_ID}/appium/stop_recording_screen'), body='{"value": "dmlkZW8="}'
    )

    assert driver.stop_recording_screen(remotePath='http://up') == 'dmlkZW8='
    assert_last_wire('POST', '/session/$sessionId/appium/stop_recording_screen', {'options': {'remotePath': 'http://up'}})
