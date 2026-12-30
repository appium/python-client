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

import pytest

from appium.webdriver.appium_service import _make_server_url


@pytest.mark.parametrize(
    ('args', 'expected_url'),
    [
        ([], 'http://127.0.0.1:4723/status'),
        (['--port=1234'], 'http://127.0.0.1:1234/status'),
        (['--address=appium.test'], 'http://appium.test:4723/status'),
        (['--base-path=/wd/hub'], 'http://127.0.0.1:4723/wd/hub/status'),
        (
            ['--address=appium.test', '--port=1234', '--base-path=/wd/hub'],
            'http://appium.test:1234/wd/hub/status',
        ),
        (
            ['--address', 'appium.test', '--port', '1234', '--base-path', '/wd/hub'],
            'http://appium.test:1234/wd/hub/status',
        ),
        (['-a', 'appium.test', '-p', '1234', '-pa', '/wd/hub'], 'http://appium.test:1234/wd/hub/status'),
        (['-a=appium.test', '-p=1234', '-pa=/wd/hub'], 'http://appium.test:1234/wd/hub/status'),
        (['-p', '1234', '--base-path=/wd/hub'], 'http://127.0.0.1:1234/wd/hub/status'),
        (['--base-path=/value=with=equals/'], 'http://127.0.0.1:4723/value=with=equals/status'),
        (['--port-extra=1234', '--address-extra=appium.test'], 'http://127.0.0.1:4723/status'),
        # Appium's argparse store action uses the last value of repeated options.
        (
            ['--base-path', '/old', '--base-path=/actual'],
            'http://127.0.0.1:4723/actual/status',
        ),
        (
            ['--base-path=/old', '-pa', '/actual/'],
            'http://127.0.0.1:4723/actual/status',
        ),
        (
            ['--port', '1234', '-p=4321'],
            'http://127.0.0.1:4321/status',
        ),
        (
            ['-p=1234', '--port', '4321'],
            'http://127.0.0.1:4321/status',
        ),
        (
            ['--address=old.example', '-a', '127.0.0.1'],
            'http://127.0.0.1:4723/status',
        ),
        (
            ['-a', '127.0.0.1', '--address=::1', '--port=1234', '-p', '4321', '-pa=/old', '--base-path=actual'],
            'http://[::1]:4321/actual/status',
        ),
        (['--port', '1234', '-p4321'], 'http://127.0.0.1:4321/status'),
        (['--port', '1234', '-p+4321'], 'http://127.0.0.1:4321/status'),
        (['-p1234', '--por=4321', '-pa', '/wd'], 'http://127.0.0.1:4321/wd/status'),
        (['--address=old', '-a127.0.0.1'], 'http://127.0.0.1:4723/status'),
        (['--base-path=/old', '--base', '/new', '--addr=::1'], 'http://[::1]:4723/new/status'),
        (['-p', '1234', '--allow-unknown-args', '--', '--port', '9'], 'http://127.0.0.1:1234/status'),
        (['--', '--address=other', '-p1234', '--base-path=/other'], 'http://127.0.0.1:4723/status'),
        (['--po', '4321', '--ba=/wd', '--ad=::1'], 'http://[::1]:4321/wd/status'),
        (['--base-path=/old', '--bas', '/new', '--add=example.org'], 'http://example.org:4723/new/status'),
        (['--ssl-cert', 'cert.pem', '--ssl-key=key.pem'], 'https://127.0.0.1:4723/status'),
        (['--ssl-c=cert.pem', '--ssl-k', 'key.pem'], 'https://127.0.0.1:4723/status'),
        (['--ssl-cert=cert.pem', '--', '--ssl-key=key.pem'], 'http://127.0.0.1:4723/status'),
        (['--p=4321', '--b=/wd', '--a=example.org', '--ssl=cert', '--ssl-k=key'], 'http://127.0.0.1:4723/status'),
        # The server adds the missing leading slash to a base path
        (['--base-path', 'wd/hub'], 'http://127.0.0.1:4723/wd/hub/status'),
        (['--base-path=wd/hub/'], 'http://127.0.0.1:4723/wd/hub/status'),
        (['-pa', 'wd'], 'http://127.0.0.1:4723/wd/status'),
        (['--base-path=/'], 'http://127.0.0.1:4723/status'),
    ],
)
def test_status_url_uses_cli_argument_values(args, expected_url):
    assert _make_server_url(args) == expected_url
