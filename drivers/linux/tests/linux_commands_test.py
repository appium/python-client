#!/usr/bin/env python

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
from typing import Any

import httpretty
import pytest

from appium.drivers.linux import LinuxDriver
from appium.drivers.linux.extensions.applicationstate import ApplicationState
from appium.webdriver.webelement import WebElement
from appium_testkit.mock_server import SESSION_ID, appium_command, get_httpretty_request_body, mock_session

WINDOWS = {'windows': ['1.1']}
STATE = {'state': ApplicationState.RUNNING_IN_FOREGROUND, 'windows': []}


def _answer(value: Any) -> LinuxDriver:
    driver = mock_session(LinuxDriver)
    httpretty.register_uri(
        httpretty.POST,
        appium_command(f'/session/{SESSION_ID}/execute/sync'),
        body=json.dumps({'value': value}),
    )
    return driver


@pytest.mark.parametrize(
    ('call', 'script', 'args', 'response', 'result'),
    [
        (
            lambda d: d.launch_app('app', arguments=['-a'], environment={'LANG': 'C'}),
            'launchApp',
            {'appPath': 'app', 'arguments': ['-a'], 'environment': {'LANG': 'C'}},
            WINDOWS,
            ['1.1'],
        ),
        (lambda d: d.activate_app(), 'activateApp', {}, WINDOWS, ['1.1']),
        (
            lambda d: d.terminate_app(process_id=42),
            'terminateApp',
            {'processId': 42},
            {'terminated': True, 'windows': []},
            True,
        ),
        (lambda d: d.query_app_state('app'), 'queryAppState', {'appPath': 'app'}, STATE, STATE),
        (lambda d: d.list_applications(), 'listApplications', None, [{'pid': 1}], [{'pid': 1}]),
        (lambda d: d.get_clipboard_text(), 'getClipboard', None, 'aMOp', 'hé'),
        (lambda d: d.list_displays(), 'listDisplays', None, [{'id': 'DP-1'}], [{'id': 'DP-1'}]),
        (lambda d: d.get_display_screenshots('DP-1'), 'screenshots', {'displayId': 'DP-1'}, [], []),
        (lambda d: d.get_window_screenshot_as_png(), 'windowScreenshot', None, 'cG5n', b'png'),
        (
            lambda d: d.start_media_stream(
                'video',
                fps=30,
                quality=80,
                scale=50,
                display_id='DP-1',
                idle_heartbeat_ms=0,
                codec='h264',
                bitrate=200000,
                batch_ms=0,
                audio=False,
            ),
            'startMediaStream',
            {
                'kind': 'video',
                'fps': 30,
                'quality': 80,
                'scale': 50,
                'displayId': 'DP-1',
                'idleHeartbeatMs': 0,
                'codec': 'h264',
                'bitrate': 200000,
                'batchMs': 0,
                'audio': False,
            },
            {'streamId': 's'},
            {'streamId': 's'},
        ),
        (lambda d: d.get_media_stream_capabilities(), 'getMediaStreamCapabilities', None, {}, {}),
        (lambda d: d.get_context_details(500), 'getContexts', {'waitForWebviewMs': 500}, [], []),
    ],
)
@httpretty.activate
def test_command_wire(call, script, args, response, result):
    driver = _answer(response)

    assert call(driver) == result
    body = get_httpretty_request_body(httpretty.last_request())
    assert body == {'script': f'linux: {script}', 'args': [] if args is None else [args]}


@pytest.mark.parametrize(
    ('call', 'script', 'args'),
    [
        (lambda d: d.set_clipboard_text('hé'), 'setClipboard', {'content': 'aMOp'}),
        (lambda d: d.stop_media_stream('s'), 'stopMediaStream', {'streamId': 's'}),
        (
            lambda d: d.scroll_by(delta_y=100),
            'scroll',
            {'x': 0, 'y': 0, 'deltaX': 0, 'deltaY': 100, 'duration': 0},
        ),
        (
            lambda d: d.scroll_by(-5, element=WebElement(d, 'e1'), x=1, y=2, duration_ms=50),
            'scroll',
            {'elementId': 'e1', 'x': 1, 'y': 2, 'deltaX': -5, 'deltaY': 0, 'duration': 50},
        ),
    ],
)
@httpretty.activate
def test_chainable_command_wire(call, script, args):
    driver = _answer(None)

    assert call(driver) is driver
    body = get_httpretty_request_body(httpretty.last_request())
    assert body == {'script': f'linux: {script}', 'args': [args]}
