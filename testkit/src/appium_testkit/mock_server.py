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
"""Mock Appium server for unit tests: no server and no device, the HTTP layer is replaced by httpretty.

Call the helpers inside a test decorated with `@httpretty.activate`.
"""

import json
from typing import TYPE_CHECKING, Any, TypeVar

import httpretty

from appium.options.common import AppiumOptions
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE

if TYPE_CHECKING:
    from httpretty.core import HTTPrettyRequestEmpty

__all__ = [
    'SESSION_ID',
    'appium_command',
    'generic_w3c_driver',
    'generic_w3c_driver_with_extensions',
    'get_httpretty_request_body',
    'mock_session',
    'register_session',
]

SESSION_ID = '1234567890'

D = TypeVar('D', bound=WebDriver)


def appium_command(command: str) -> str:
    """Return the URL of a server command, e.g. `appium_command('/session/1234567890/url')`"""
    return (
        f'{SERVER_URL_BASE}{command}'
        if SERVER_URL_BASE.endswith('/') or command.startswith('/')
        else f'{SERVER_URL_BASE}/{command}'
    )


def register_session(capabilities: dict[str, Any] | None = None, session_id: str = SESSION_ID) -> None:
    """Make the mock server answer `POST /session` with the given session id and capabilities"""
    body = json.dumps({'sessionId': session_id, 'capabilities': capabilities or {}})
    httpretty.register_uri(httpretty.POST, appium_command('/session'), body=body)


def mock_session(
    driver_class: type[D] = WebDriver,  # type: ignore[assignment]
    options: AppiumOptions | None = None,
    capabilities: dict[str, Any] | None = None,
    session_id: str = SESSION_ID,
    **kwargs: Any,
) -> D:
    """Start a session of `driver_class` against the mock server

    Args:
        driver_class: The driver (or the core `WebDriver`) to instantiate
        options: The options of the session; plain `AppiumOptions` by default
        capabilities: The capabilities the mock server returns for the new session
        session_id: The id of the new session
        kwargs: Passed to the driver constructor, e.g. `extensions`
    """
    register_session(capabilities, session_id)
    return driver_class(SERVER_URL_BASE, options=options or AppiumOptions(), **kwargs)


def generic_w3c_driver(extensions: Any = None) -> WebDriver:
    """A driver-agnostic session (the core `WebDriver`)"""
    caps = {'platformName': 'Mock', 'automationName': 'Mock'}
    return mock_session(WebDriver, AppiumOptions().load_capabilities(caps), caps, extensions=extensions)


def generic_w3c_driver_with_extensions(extensions: Any) -> WebDriver:
    """A driver-agnostic session with the given extensions"""
    return generic_w3c_driver(extensions=extensions)


def get_httpretty_request_body(request: 'HTTPrettyRequestEmpty') -> dict[str, Any]:
    """The utf-8 decoded JSON body of a recorded request"""
    return json.loads(request.body.decode('utf-8'))
