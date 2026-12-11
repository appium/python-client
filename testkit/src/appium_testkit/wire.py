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
"""Golden-wire assertions: what the client sent to the server (method, path, JSON body)."""

import json
from typing import Any

import httpretty

from appium_testkit.mock_server import SESSION_ID

__all__ = ['assert_last_wire', 'last_wire']


def last_wire() -> tuple[str, str, Any]:
    """The method, path and decoded JSON body (None when empty) of the last request the mock server received"""
    request = httpretty.last_request()
    body = request.body.decode('utf-8') if request.body else ''
    return request.method, request.path, json.loads(body) if body else None


def assert_last_wire(method: str, path: str, body: Any = None) -> None:
    """Assert the last request. `$sessionId` in `path` stands for the mock session id; `body=None` means no body"""
    expected = (method, path.replace('$sessionId', SESSION_ID), body)
    assert last_wire() == expected
