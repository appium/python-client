"""One wire contract for the Android command layer that UiAutomator2 and Espresso share (each keeps its own copy of the code).

Every case calls a driver method and states the `mobile:` script and arguments the server must receive. A driver's tests run the
whole table: `@pytest.mark.parametrize('case', ANDROID_MOBILE_COMMANDS, ids=lambda c: c.id)`, then `run_case(driver, case)`.
"""

import base64
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import httpretty

from appium_testkit.mock_server import SESSION_ID, appium_command
from appium_testkit.wire import assert_last_wire

__all__ = ['ANDROID_MOBILE_COMMANDS', 'Case', 'cases_for', 'run_case']


@dataclass(frozen=True)
class Case:
    id: str
    call: Callable[[Any], Any]
    script: str
    args: list[Any] = field(default_factory=list)
    response: Any = None
    result: Any = None  # compared with the return value of `call` unless `check_result` is False
    check_result: bool = True
    only: tuple[str, ...] = ()  # drivers that implement it; empty means both
    before: tuple[str, list[Any]] | None = None  # the script and args of the request before the last one


def cases_for(driver: str) -> list['Case']:
    """The cases of `driver` ('uiautomator2' or 'espresso')"""
    return [c for c in ANDROID_MOBILE_COMMANDS if not c.only or driver in c.only]


def run_case(driver: Any, case: Case) -> None:
    """Run one case inside a test decorated with `@httpretty.activate`"""
    httpretty.register_uri(
        httpretty.POST, appium_command(f'/session/{SESSION_ID}/execute/sync'), body=json.dumps({'value': case.response})
    )
    result = case.call(driver)
    assert_last_wire('POST', '/session/$sessionId/execute/sync', {'script': case.script, 'args': case.args})
    if case.before:
        # httpretty records every POST twice: drop the consecutive duplicates before looking back
        bodies = [r.body for r in httpretty.latest_requests()]
        distinct = [b for i, b in enumerate(bodies) if i == 0 or b != bodies[i - 1]]
        previous = json.loads(distinct[-2].decode('utf-8'))
        assert (previous['script'], previous['args']) == case.before
    if case.check_result:
        assert result == case.result


_APP = {'appId': 'com.app', 'bundleId': 'com.app'}

ANDROID_MOBILE_COMMANDS = [
    Case('current_activity', lambda d: d.current_activity, 'mobile: getCurrentActivity', [], '.Main', '.Main'),
    Case('wait_activity', lambda d: d.wait_activity('.Main', 1), 'mobile: getCurrentActivity', [], '.Main', True),
    Case('current_package', lambda d: d.current_package, 'mobile: getCurrentPackage', [], 'com.app', 'com.app'),
    Case(
        'open_notifications',
        lambda d: d.open_notifications(),
        'mobile: openNotifications',
        [],
        None,
        None,
        False,
        only=('uiautomator2',),
    ),
    Case('background_app', lambda d: d.background_app(3), 'mobile: backgroundApp', [{'seconds': 3}], None, None, False),
    Case('is_app_installed', lambda d: d.is_app_installed('com.app'), 'mobile: isAppInstalled', [_APP], True, True),
    Case(
        'install_app',
        lambda d: d.install_app('a.apk'),
        'mobile: installApp',
        [{'app': 'a.apk', 'appPath': 'a.apk'}],
        None,
        None,
        False,
    ),
    Case('remove_app', lambda d: d.remove_app('com.app'), 'mobile: removeApp', [_APP], None, None, False),
    Case('terminate_app', lambda d: d.terminate_app('com.app'), 'mobile: terminateApp', [_APP], True, True),
    Case('activate_app', lambda d: d.activate_app('com.app'), 'mobile: activateApp', [_APP], None, None, False),
    Case('query_app_state', lambda d: d.query_app_state('com.app'), 'mobile: queryAppState', [_APP], 4, 4),
    Case(
        'app_strings',
        lambda d: d.app_strings('en', 'f.xml'),
        'mobile: getAppStrings',
        [{'language': 'en', 'stringFile': 'f.xml'}],
        {'k': 'v'},
        {'k': 'v'},
    ),
    Case(
        'set_clipboard',
        lambda d: d.set_clipboard(b'hi', 'plaintext', 'lbl'),
        'mobile: setClipboard',
        [{'content': base64.b64encode(b'hi').decode(), 'contentType': 'plaintext', 'label': 'lbl'}],
        None,
        None,
        False,
    ),
    Case(
        'set_clipboard_text',
        lambda d: d.set_clipboard_text('hi', 'lbl'),
        'mobile: setClipboard',
        [{'content': base64.b64encode(b'hi').decode(), 'contentType': 'plaintext', 'label': 'lbl'}],
        None,
        None,
        False,
    ),
    Case(
        'get_clipboard',
        lambda d: d.get_clipboard(),
        'mobile: getClipboard',
        [{'contentType': 'plaintext'}],
        base64.b64encode(b'hi').decode(),
        b'hi',
    ),
    Case(
        'get_clipboard_text',
        lambda d: d.get_clipboard_text(),
        'mobile: getClipboard',
        [{'contentType': 'plaintext'}],
        base64.b64encode(b'hi').decode(),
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
    Case('get_display_density', lambda d: d.get_display_density(), 'mobile: getDisplayDensity', [], 560, 560),
    Case(
        'make_gsm_call',
        lambda d: d.make_gsm_call('555', 'call'),
        'mobile: gsmCall',
        [{'phoneNumber': '555', 'action': 'call'}],
        None,
        None,
        False,
    ),
    Case('set_gsm_signal', lambda d: d.set_gsm_signal(4), 'mobile: gsmSignal', [{'strength': 4}], None, None, False),
    Case('set_gsm_voice', lambda d: d.set_gsm_voice('home'), 'mobile: gsmVoice', [{'state': 'home'}], None, None, False),
    Case('lock', lambda d: d.lock(5), 'mobile: lock', [{'seconds': 5}], None, None, False),
    Case('is_locked', lambda d: d.is_locked(), 'mobile: isLocked', [], True, True),
    Case('shake', lambda d: d.shake(), 'mobile: shake', [], None, None, False),
    Case('finger_print', lambda d: d.finger_print(2), 'mobile: fingerprint', [{'fingerprintId': 2}], None, None, False),
    Case('hide_keyboard', lambda d: d.hide_keyboard(), 'mobile: hideKeyboard', [{}], None, None, False),
    Case(
        'hide_keyboard_with_key',
        lambda d: d.hide_keyboard(key='Done'),
        'mobile: hideKeyboard',
        [{'keys': ['Done']}],
        None,
        None,
        False,
    ),
    Case('is_keyboard_shown', lambda d: d.is_keyboard_shown(), 'mobile: isKeyboardShown', [], True, True),
    Case('keyevent', lambda d: d.keyevent(66, 1), 'mobile: pressKey', [{'keycode': 66, 'metastate': 1}], None, None, False),
    Case(
        'press_keycode',
        lambda d: d.press_keycode(66, 1, 2),
        'mobile: pressKey',
        [{'keycode': 66, 'metastate': 1, 'flags': 2}],
        None,
        None,
        False,
    ),
    Case(
        'long_press_keycode',
        lambda d: d.long_press_keycode(66),
        'mobile: pressKey',
        [{'keycode': 66, 'isLongPress': True}],
        None,
        None,
        False,
    ),
    Case('toggle_location_services', lambda d: d.toggle_location_services(), 'mobile: toggleGps', [], None, None, False),
    Case(
        'network_connection',
        lambda d: d.network_connection,
        'mobile: getConnectivity',
        [],
        {'wifi': True, 'data': False, 'airplaneMode': False},
        2,
    ),
    # setConnectivity is followed by a read-back
    Case(
        'set_network_connection',
        lambda d: d.set_network_connection(6),
        'mobile: getConnectivity',
        [],
        {'wifi': True, 'data': False, 'airplaneMode': False},
        2,
        before=('mobile: setConnectivity', [{'wifi': True, 'data': True, 'airplaneMode': False}]),
    ),
    Case(
        'toggle_wifi',
        lambda d: d.toggle_wifi(),
        'mobile: setConnectivity',
        [{'wifi': False}],
        {'wifi': True, 'data': False, 'airplaneMode': False},
        None,
        False,
    ),
    Case(
        'set_network_speed',
        lambda d: d.set_network_speed('edge'),
        'mobile: networkSpeed',
        [{'speed': 'edge'}],
        None,
        None,
        False,
    ),
    Case(
        'get_performance_data',
        lambda d: d.get_performance_data('com.app', 'cpuinfo'),
        'mobile: getPerformanceData',
        [{'packageName': 'com.app', 'dataType': 'cpuinfo'}],
        [['a']],
        [['a']],
    ),
    Case(
        'get_performance_data_types',
        lambda d: d.get_performance_data_types(),
        'mobile: getPerformanceDataTypes',
        [],
        ['cpuinfo'],
        ['cpuinfo'],
    ),
    Case(
        'set_power_capacity', lambda d: d.set_power_capacity(50), 'mobile: powerCapacity', [{'percent': 50}], None, None, False
    ),
    Case('set_power_ac', lambda d: d.set_power_ac('on'), 'mobile: powerAc', [{'state': 'on'}], None, None, False),
    Case(
        'pull_file',
        lambda d: d.pull_file('/sdcard/a'),
        'mobile: pullFile',
        [{'remotePath': '/sdcard/a'}],
        'ZGF0YQ==',
        'ZGF0YQ==',
    ),
    Case(
        'pull_folder',
        lambda d: d.pull_folder('/sdcard'),
        'mobile: pullFolder',
        [{'remotePath': '/sdcard'}],
        'ZGF0YQ==',
        'ZGF0YQ==',
    ),
    Case(
        'push_file',
        lambda d: d.push_file('/sdcard/a', base64data='ZGF0YQ=='),
        'mobile: pushFile',
        [{'remotePath': '/sdcard/a', 'payload': 'ZGF0YQ=='}],
        None,
        None,
        False,
    ),
    Case(
        'send_sms',
        lambda d: d.send_sms('555', 'hello'),
        'mobile: sendSms',
        [{'phoneNumber': '555', 'message': 'hello'}],
        None,
        None,
        False,
    ),
    Case(
        'get_system_bars',
        lambda d: d.get_system_bars(),
        'mobile: getSystemBars',
        [],
        {'statusBar': {'visible': True}},
        {'statusBar': {'visible': True}},
    ),
]
