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
import threading
from unittest.mock import patch

import httpretty
import pytest
import urllib3
from selenium.common.exceptions import InvalidArgumentException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.client_config import ClientConfig

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.appium_connection import AppiumConnection
from appium.webdriver.client_config import AppiumClientConfig
from appium.webdriver.mobilecommand import MobileCommand
from appium.webdriver.webdriver import ExtensionBase, WebDriver, _get_remote_connection_and_client_config
from test.helpers.constants import SERVER_URL_BASE
from test.unit.helper.test_helper import (
    android_w3c_driver,
    appium_command,
    get_httpretty_request_body,
    ios_w3c_driver,
    ios_w3c_driver_with_extensions,
)


def register_removed_session_endpoint():
    httpretty.register_uri(
        httpretty.GET,
        appium_command('/session/1234567890'),
        status=404,
        body=json.dumps({'value': {'error': 'unknown command', 'message': 'Unknown endpoint'}}),
    )


class CustomConnectionWithoutInit(AppiumConnection):
    pass


class BrokenExtension(ExtensionBase):
    def method_name(self):
        return 'broken_command'

    def broken_command(self):
        return self.execute()

    def add_command(self):
        raise ValueError('invalid extension')


class TestWebDriverWebDriver:
    @httpretty.activate
    def test_create_session(self):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body='{ "value": {"sessionId": "session-id", "capabilities": {"deviceName": "Android Emulator"}} }',
        )

        desired_caps = {
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
        }
        driver = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options().load_capabilities(desired_caps))

        # This tests counts the same request twice on Azure only for now (around 20th May, 2021). Local running works.
        # Should investigate the cause.
        # assert len(httpretty.HTTPretty.latest_requests) == 1

        request = httpretty.HTTPretty.latest_requests[0]
        assert request.headers['content-type'] == 'application/json;charset=UTF-8'
        assert request.headers['user-agent'].startswith('appium/')
        assert '(selenium/' in request.headers['user-agent']

        request_json = json.loads(httpretty.HTTPretty.latest_requests[0].body.decode('utf-8'))
        assert request_json.get('capabilities') is not None
        assert request_json['capabilities']['alwaysMatch'] == {
            'platformName': 'Android',
            'appium:deviceName': 'Android Emulator',
            'appium:app': 'path/to/app',
            'appium:automationName': 'UIAutomator2',
        }
        assert request_json.get('desiredCapabilities') is None

        assert driver.session_id == 'session-id'

    @pytest.mark.parametrize(
        'get_remote_args',
        [
            pytest.param(lambda url: {'command_executor': url}, id='url'),
            pytest.param(lambda url: {'client_config': AppiumClientConfig(remote_server_addr=url)}, id='appium_client_config'),
            pytest.param(
                lambda url: {'command_executor': url, 'client_config': ClientConfig(remote_server_addr=url)},
                id='selenium_client_config',
            ),
            pytest.param(lambda url: {'command_executor': AppiumConnection(remote_server_addr=url)}, id='connection'),
            pytest.param(
                lambda url: {'command_executor': CustomConnectionWithoutInit(remote_server_addr=url)}, id='custom_connection'
            ),
        ],
    )
    @httpretty.activate
    def test_create_session_server_url_with_trailing_slash(self, get_remote_args):
        # Selenium appends '/session' straight to the server address. Appium server answers
        # '//session' with 404, so the client must drop the trailing slash.
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body='{ "value": {"sessionId": "session-id", "capabilities": {"deviceName": "Android Emulator"}} }',
        )
        httpretty.register_uri(
            httpretty.GET,
            f'{SERVER_URL_BASE}/session/session-id/contexts',
            body=json.dumps({'value': ['NATIVE_APP']}),
        )

        driver = webdriver.Remote(options=UiAutomator2Options(), **get_remote_args(f'{SERVER_URL_BASE}/'))

        assert driver.command_executor.client_config.remote_server_addr == SERVER_URL_BASE
        assert httpretty.last_request().path == '/session'
        assert driver.session_id == 'session-id'
        assert driver.contexts == ['NATIVE_APP']
        assert httpretty.last_request().path == '/session/session-id/contexts'

    @pytest.mark.parametrize('capabilities', [None, {'platformName': 'Android'}])
    @httpretty.activate
    def test_attach_to_existing_session(self, capabilities):
        httpretty.register_uri(
            httpretty.GET,
            f'{SERVER_URL_BASE}/session/existing-id/contexts',
            body=json.dumps({'value': ['NATIVE_APP']}),
        )
        driver = webdriver.Remote.attach_to('existing-id', SERVER_URL_BASE, capabilities=capabilities)

        assert not httpretty.latest_requests()
        assert driver.session_id == 'existing-id'
        assert driver.capabilities == (capabilities or {})
        assert driver.contexts == ['NATIVE_APP']

    @httpretty.activate
    def test_quit_attached_session(self):
        httpretty.register_uri(httpretty.DELETE, f'{SERVER_URL_BASE}/session/existing-id', body='{"value": null}')
        config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE, direct_connection=True)
        driver = webdriver.Remote.attach_to('existing-id', client_config=config)
        driver.quit()

        assert httpretty.last_request().method == 'DELETE'
        assert httpretty.last_request().path.endswith('/session/existing-id')

    @pytest.mark.parametrize('session_id', ['', '   ', None])
    def test_attach_to_rejects_invalid_session_id(self, session_id):
        with pytest.raises(InvalidArgumentException, match='session_id'):
            webdriver.Remote.attach_to(session_id)

    @httpretty.activate
    def test_create_session_change_session_id(self):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body='{ "sessionId": "session-id", "capabilities": {"deviceName": "Android Emulator"} }',
        )

        httpretty.register_uri(
            httpretty.GET,
            f'{SERVER_URL_BASE}/session/another-session-id/title',
            body='{ "value": "title on another session id"}',
        )

        options = UiAutomator2Options().set_capability('deviceName', 'Android Emulator').set_capability('app', 'path/to/app')
        driver = webdriver.Remote(SERVER_URL_BASE, options=options)

        # current session
        assert driver.session_id == 'session-id'

        # call against another session id
        driver.session_id = 'another-session-id'
        assert driver.title == 'title on another session id'
        assert driver.session_id == 'another-session-id'

    @httpretty.activate
    def test_create_session_register_uridirect(self):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps(
                {
                    'sessionId': 'session-id',
                    'capabilities': {
                        'deviceName': 'Android Emulator',
                        'directConnectProtocol': 'http',
                        'directConnectHost': 'localhost2',
                        'directConnectPort': 4800,
                        'directConnectPath': '/special/path/wd/hub',
                    },
                }
            ),
        )

        httpretty.register_uri(
            httpretty.GET,
            'http://localhost2:4800/special/path/wd/hub/session/session-id/contexts',
            body=json.dumps({'value': ['NATIVE_APP', 'CHROMIUM']}),
        )

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
            'automationName': 'UIAutomator2',
        }
        client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE, direct_connection=True)
        driver = webdriver.Remote(
            SERVER_URL_BASE,
            options=UiAutomator2Options().load_capabilities(desired_caps),
            client_config=client_config,
        )

        assert driver.command_executor._client_config.remote_server_addr == 'http://localhost2:4800/special/path/wd/hub'
        assert driver.contexts == ['NATIVE_APP', 'CHROMIUM']
        assert isinstance(driver.command_executor, AppiumConnection)

    @httpretty.activate
    def test_create_session_register_uridirect_ipv6_host(self):
        for host, expected_host in (('::1', '[::1]'), ('[::1]', '[::1]'), ('2001:db8::5', '[2001:db8::5]')):
            httpretty.register_uri(
                httpretty.POST,
                f'{SERVER_URL_BASE}/session',
                body=json.dumps(
                    {
                        'sessionId': 'session-id',
                        'capabilities': {
                            'deviceName': 'Android Emulator',
                            'directConnectProtocol': 'http',
                            'directConnectHost': host,
                            'directConnectPort': 4800,
                            'directConnectPath': '/wd/hub',
                        },
                    }
                ),
            )

            client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE, direct_connection=True)
            driver = webdriver.Remote(
                SERVER_URL_BASE,
                options=UiAutomator2Options().load_capabilities({'platformName': 'Android'}),
                client_config=client_config,
            )

            assert driver.command_executor._client_config.remote_server_addr == f'http://{expected_host}:4800/wd/hub'

    @httpretty.activate
    def test_create_session_register_uridirect_keeps_client_config(self):
        """The client configuration given by a user must survive the direct connect switch.
        https://github.com/appium/python-client/issues/855
        """
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps(
                {
                    'sessionId': 'session-id',
                    'capabilities': {
                        'deviceName': 'Android Emulator',
                        'directConnectProtocol': 'http',
                        'directConnectHost': 'localhost2',
                        'directConnectPort': 4800,
                        'directConnectPath': '/special/path/wd/hub',
                    },
                }
            ),
        )

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
            'automationName': 'UIAutomator2',
        }
        client_config = AppiumClientConfig(
            remote_server_addr=SERVER_URL_BASE,
            direct_connection=True,
            timeout=5,
            username='user',
            password='pass',
            user_agent='custom-agent',
            init_args_for_pool_manager={'init_args_for_pool_manager': {'retries': 3}},
        )
        driver = webdriver.Remote(
            SERVER_URL_BASE,
            options=UiAutomator2Options().load_capabilities(desired_caps),
            client_config=client_config,
        )

        new_client_config = driver.command_executor.client_config
        assert isinstance(new_client_config, AppiumClientConfig)
        assert new_client_config.remote_server_addr == 'http://localhost2:4800/special/path/wd/hub'
        assert new_client_config.timeout == 5
        assert new_client_config.username == 'user'
        assert new_client_config.password == 'pass'
        assert new_client_config.user_agent == 'custom-agent'
        assert new_client_config.init_args_for_pool_manager == {'init_args_for_pool_manager': {'retries': 3}}
        assert new_client_config.direct_connection
        assert new_client_config.keep_alive == client_config.keep_alive

        # the configuration instance given by a user must not be modified in-place
        assert client_config.remote_server_addr == SERVER_URL_BASE

    @httpretty.activate
    def test_create_session_register_uridirect_no_direct_connect_path(self):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps(
                {
                    'sessionId': 'session-id',
                    'capabilities': {
                        'deviceName': 'Android Emulator',
                        'directConnectProtocol': 'http',
                        'directConnectHost': 'localhost2',
                        'directConnectPort': 4800,
                    },
                }
            ),
        )

        httpretty.register_uri(
            httpretty.GET,
            f'{SERVER_URL_BASE}/session/session-id/contexts',
            body=json.dumps({'value': ['NATIVE_APP', 'CHROMIUM']}),
        )

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
            'automationName': 'UIAutomator2',
        }
        client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE, direct_connection=True)
        driver = webdriver.Remote(
            SERVER_URL_BASE, options=UiAutomator2Options().load_capabilities(desired_caps), client_config=client_config
        )

        assert driver.command_executor._client_config.remote_server_addr == SERVER_URL_BASE
        assert driver.contexts == ['NATIVE_APP', 'CHROMIUM']
        assert isinstance(driver.command_executor, AppiumConnection)

    @httpretty.activate
    def test_create_session_register_uridirect_with_appium_prefix(self):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps(
                {
                    'sessionId': 'session-id',
                    'capabilities': {
                        'deviceName': 'Android Emulator',
                        'appium:directConnectProtocol': 'https',
                        'appium:directConnectHost': 'localhost2',
                        'appium:directConnectPort': 4800,
                        'appium:directConnectPath': '/special/path/wd/hub',
                    },
                }
            ),
        )

        httpretty.register_uri(
            httpretty.GET,
            'https://localhost2:4800/special/path/wd/hub/session/session-id/contexts',
            body=json.dumps({'value': ['NATIVE_APP', 'CHROMIUM']}),
        )

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
            'automationName': 'UIAutomator2',
        }
        client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE, direct_connection=True)
        driver = webdriver.Remote(
            SERVER_URL_BASE,
            options=UiAutomator2Options().load_capabilities(desired_caps),
            client_config=client_config,
        )

        assert driver.command_executor._client_config.remote_server_addr == 'https://localhost2:4800/special/path/wd/hub'
        assert driver.contexts == ['NATIVE_APP', 'CHROMIUM']
        assert isinstance(driver.command_executor, AppiumConnection)

    @httpretty.activate
    def test_create_session_register_uridirect_prefers_appium_prefix(self):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps(
                {
                    'sessionId': 'session-id',
                    'capabilities': {
                        'deviceName': 'Android Emulator',
                        'directConnectProtocol': 'http',
                        'directConnectHost': 'legacy-host',
                        'directConnectPort': 4723,
                        'directConnectPath': '/wd/hub',
                        'appium:directConnectProtocol': 'https',
                        'appium:directConnectHost': 'w3c-host',
                        'appium:directConnectPort': 4800,
                        'appium:directConnectPath': '/w3c/path',
                    },
                }
            ),
        )

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
            'automationName': 'UIAutomator2',
        }
        client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE, direct_connection=True)
        driver = webdriver.Remote(
            SERVER_URL_BASE,
            options=UiAutomator2Options().load_capabilities(desired_caps),
            client_config=client_config,
        )

        assert driver.command_executor._client_config.remote_server_addr == 'https://w3c-host:4800/w3c/path'

    @httpretty.activate
    def test_create_session_register_uridirect_ignores_empty_values(self):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps(
                {
                    'sessionId': 'session-id',
                    'capabilities': {
                        'deviceName': 'Android Emulator',
                        'appium:directConnectProtocol': 'http',
                        'appium:directConnectHost': '',
                        'appium:directConnectPort': 4800,
                        'appium:directConnectPath': None,
                    },
                }
            ),
        )

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
            'automationName': 'UIAutomator2',
        }
        client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE, direct_connection=True)
        driver = webdriver.Remote(
            SERVER_URL_BASE,
            options=UiAutomator2Options().load_capabilities(desired_caps),
            client_config=client_config,
        )

        assert driver.command_executor._client_config.remote_server_addr == SERVER_URL_BASE

    @pytest.mark.parametrize('prefix', ['', 'appium:'])
    @pytest.mark.parametrize('path', ['', '/', None])
    @httpretty.activate
    def test_direct_connect_root_path(self, prefix, path):
        caps = {
            f'{prefix}directConnectProtocol': 'http',
            f'{prefix}directConnectHost': 'localhost2',
            f'{prefix}directConnectPort': 4800,
            f'{prefix}directConnectPath': path,
        }
        # An explicit empty prefixed path must win over a legacy path.
        if prefix:
            caps['directConnectPath'] = '/legacy' if path is not None else None
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps({'sessionId': 'session-id', 'capabilities': caps}),
        )
        # A root path must leave no trailing slash. The server does not route '//session/...'.
        endpoint = SERVER_URL_BASE if path is None else 'http://localhost2:4800'
        httpretty.register_uri(
            httpretty.GET,
            f'{endpoint}/session/session-id/contexts',
            body=json.dumps({'value': ['NATIVE_APP']}),
        )
        driver = webdriver.Remote(
            options=UiAutomator2Options(),
            client_config=AppiumClientConfig(remote_server_addr=SERVER_URL_BASE, direct_connection=True),
        )
        assert driver.command_executor.client_config.remote_server_addr == endpoint
        assert driver.contexts == ['NATIVE_APP']

    @pytest.mark.parametrize('keep_alive', [True, False])
    def test_direct_connect_rebuilds_proxy_pool(self, monkeypatch, keep_alive):
        monkeypatch.setenv('http_proxy', 'http://proxy:8080')
        monkeypatch.setenv('no_proxy', 'grid')
        config = AppiumClientConfig(remote_server_addr='http://grid:4444', keep_alive=keep_alive)
        connection = AppiumConnection(client_config=config)
        assert connection._proxy_url is None
        driver = WebDriver.__new__(WebDriver)
        driver.command_executor = connection
        driver.caps = {
            'directConnectProtocol': 'http',
            'directConnectHost': 'node',
            'directConnectPort': 4723,
            'directConnectPath': '',
        }
        with patch.object(connection, '_get_connection_manager', wraps=connection._get_connection_manager) as manager:
            if keep_alive:
                old_pool = connection._conn
                with patch.object(old_pool, 'clear', wraps=old_pool.clear) as clear:
                    driver._update_command_executor(keep_alive)
                clear.assert_called_once()
                assert connection._conn is not old_pool
                assert isinstance(connection._conn, urllib3.ProxyManager)
                manager.assert_called_once()
            else:
                driver._update_command_executor(keep_alive)
                manager.assert_not_called()
        assert connection._proxy_url == 'http://proxy:8080'
        assert config.remote_server_addr == 'http://grid:4444'
        connection.close()

    @pytest.mark.parametrize('keep_alive', [True, False])
    @httpretty.activate
    def test_create_session_register_uridirect_with_custom_connection(self, keep_alive):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps(
                {
                    'sessionId': 'session-id',
                    'capabilities': {
                        'deviceName': 'Android Emulator',
                        'appium:directConnectProtocol': 'http',
                        'appium:directConnectHost': 'localhost2',
                        'appium:directConnectPort': 4800,
                        'appium:directConnectPath': '/special/path/wd/hub',
                    },
                }
            ),
        )

        class CustomAppiumConnection(AppiumConnection):
            def __init__(self, token, client_config):
                super().__init__(client_config=client_config)
                self.token = token

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
            'automationName': 'UIAutomator2',
        }
        client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE, direct_connection=True, keep_alive=keep_alive)
        custom_connection = CustomAppiumConnection('custom-token', client_config=client_config)
        state = object()
        custom_connection.state = state
        custom_connection._commands = custom_connection._commands.copy()
        custom_connection.add_command('custom_command', 'GET', '/session/$sessionId/custom')
        httpretty.register_uri(
            httpretty.GET,
            'http://localhost2:4800/special/path/wd/hub/session/session-id/custom',
            body=json.dumps({'value': 'custom-result'}),
        )
        driver = webdriver.Remote(
            custom_connection,
            options=UiAutomator2Options().load_capabilities(desired_caps),
        )

        assert driver.command_executor is custom_connection
        assert custom_connection.token == 'custom-token'
        assert custom_connection.state is state
        assert client_config.remote_server_addr == SERVER_URL_BASE
        assert driver.command_executor.client_config.keep_alive is keep_alive
        assert driver.execute('custom_command')['value'] == 'custom-result'
        assert driver.command_executor._client_config.remote_server_addr == 'http://localhost2:4800/special/path/wd/hub'

    @httpretty.activate
    def test_create_session_remote_server_addr_treatment_with_appiumclientconfig(self):
        # remote server add in AppiumRemoteCong will be prior than the string of 'command_executor'
        # as same as Selenium behavior.
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps(
                {
                    'sessionId': 'session-id',
                    'capabilities': {
                        'deviceName': 'Android Emulator',
                    },
                }
            ),
        )

        httpretty.register_uri(
            httpretty.GET,
            f'{SERVER_URL_BASE}/session/session-id/contexts',
            body=json.dumps({'value': ['NATIVE_APP', 'CHROMIUM']}),
        )

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
            'automationName': 'UIAutomator2',
        }
        client_config = AppiumClientConfig(remote_server_addr=SERVER_URL_BASE, direct_connection=True)
        driver = webdriver.Remote(
            'http://localhost:8080/something/path',
            options=UiAutomator2Options().load_capabilities(desired_caps),
            client_config=client_config,
        )

        assert driver.command_executor._client_config.remote_server_addr == SERVER_URL_BASE
        assert isinstance(driver.command_executor, AppiumConnection)

    @httpretty.activate
    @pytest.mark.parametrize('details', [{'platformName': 'iOS'}, {'platformName': 'iOS', 'events': {'started': [1]}}])
    def test_legacy_session_details(self, details):
        driver = ios_w3c_driver()
        httpretty.register_uri(httpretty.GET, appium_command('/session/1234567890'), body=json.dumps({'value': details}))
        assert driver.execute(MobileCommand.GET_CAPABILITIES)['value'] == details
        with patch('appium.webdriver.extensions.session.logger.warning') as warn:
            assert driver.events == details.get('events', {})
        if 'events' in details:
            warn.assert_not_called()
        else:
            warn.assert_called_once()

    @httpretty.activate
    def test_get_session_capabilities(self):
        driver = ios_w3c_driver()
        register_removed_session_endpoint()
        capabilities = {'platformName': 'iOS'}
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890/appium/capabilities'),
            body=json.dumps({'value': {'capabilities': capabilities}}),
        )
        assert driver.execute(MobileCommand.GET_CAPABILITIES)['value'] == capabilities
        httpretty.register_uri(
            httpretty.POST, appium_command('/session/1234567890/appium/events'), body=json.dumps({'value': {'started': [1]}})
        )
        assert driver.events == {'started': [1]}
        assert sum(request.path == '/session/1234567890' for request in httpretty.latest_requests()) == 1

    @httpretty.activate
    @pytest.mark.parametrize('value', [None, {}, [], {'capabilities': []}])
    def test_invalid_session_capabilities_response(self, value):
        driver = ios_w3c_driver()
        register_removed_session_endpoint()
        httpretty.register_uri(
            httpretty.GET, appium_command('/session/1234567890/appium/capabilities'), body=json.dumps({'value': value})
        )
        with pytest.raises(WebDriverException, match='Expected a capabilities dictionary'):
            driver.execute(MobileCommand.GET_CAPABILITIES)

    @httpretty.activate
    def test_events_logs_unexpected_error(self):
        driver = ios_w3c_driver()
        error = Exception('Connection lost')
        with (
            patch.object(driver, 'execute', side_effect=error),
            patch('appium.webdriver.extensions.session.logger.warning') as warn,
        ):
            assert driver.events == {}
        warn.assert_called_once_with('Could not find events information in the session. Error: %s', error)

    @httpretty.activate
    def test_get_events(self):
        driver = ios_w3c_driver()
        register_removed_session_endpoint()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/appium/events'),
            body=json.dumps({'value': {'simStarted': [1234567890]}}),
        )
        assert driver.events == {'simStarted': [1234567890]}
        assert driver.events == {'simStarted': [1234567890]}
        requests = [request.path for request in httpretty.latest_requests() if request.method == 'GET']
        assert requests == ['/session/1234567890']

    @httpretty.activate
    @pytest.mark.parametrize('body', [{'value': {}}, {}])
    def test_get_events_catches_missing_events(self, body):
        driver = ios_w3c_driver()
        register_removed_session_endpoint()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/appium/events'), body=json.dumps(body))
        assert driver.events == {}

    @httpretty.activate
    @pytest.mark.parametrize('by', [By.ID, By.NAME, By.CLASS_NAME])
    def test_find_element_keeps_locator_strategy(self, by):
        # Selenium's default LocatorConverter rewrites these strategies to 'css selector',
        # which Appium native contexts do not support.
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/element'),
            body='{"value": {"element-6066-11e4-a52e-4f735466cecf": "element-id"}}',
        )
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/element/element-id/element'),
            body='{"value": {"element-6066-11e4-a52e-4f735466cecf": "child-element-id"}}',
        )
        el = driver.find_element(by=by, value='foo')
        d = get_httpretty_request_body(httpretty.last_request())
        assert d == {'using': by, 'value': 'foo'}

        el.find_element(by=by, value='bar')
        d = get_httpretty_request_body(httpretty.last_request())
        assert d == {'using': by, 'value': 'bar'}

    @httpretty.activate
    def test_session_catches_error(self):
        driver = ios_w3c_driver()
        register_removed_session_endpoint()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/appium/events'),
            status=404,
            body=json.dumps({'value': {'error': 'invalid session id', 'message': 'Session ended'}}),
        )
        assert driver.events == {}

    @pytest.fixture
    def broken_extension(self):
        # Registration binds the method on WebDriver before add_command raises.
        with patch.object(WebDriver, 'broken_command', create=True):
            yield BrokenExtension

    @pytest.mark.parametrize('delete_status', [200, 500])
    @httpretty.activate
    def test_extension_failure_quits_new_session(self, delete_status, broken_extension):
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session'),
            body=json.dumps({'value': {'sessionId': 'new', 'capabilities': {}}}),
        )
        response = None if delete_status == 200 else {'error': 'unknown error', 'message': 'quit failed'}
        httpretty.register_uri(
            httpretty.DELETE,
            appium_command('/session/new'),
            status=delete_status,
            body=json.dumps({'value': response}),
        )

        with pytest.raises(ValueError, match='invalid extension'):
            webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options(), extensions=[broken_extension])

        assert [r.path for r in httpretty.latest_requests() if r.method == 'DELETE'] == ['/session/new']

    @httpretty.activate
    def test_extension_failure_preserves_attached_session(self, broken_extension):
        with pytest.raises(ValueError, match='invalid extension'):
            webdriver.Remote.attach_to('existing', SERVER_URL_BASE, extensions=[broken_extension])

        assert not httpretty.latest_requests()

    @httpretty.activate
    def test_add_command(self):
        class CustomURLCommand(ExtensionBase):
            def method_name(self):
                return 'test_command'

            def test_command(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/url'

        driver = ios_w3c_driver_with_extensions([CustomURLCommand])
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890/path/to/custom/url'),
            body=json.dumps({'value': {}}),
        )
        result = driver.test_command()

        assert result == {}
        driver.delete_extensions()

    @httpretty.activate
    def test_extensions_are_isolated_per_driver_instance(self):
        class CustomURLCommandA(ExtensionBase):
            def method_name(self):
                return 'test_command'

            def test_command(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/a'

        class CustomURLCommandB(ExtensionBase):
            def method_name(self):
                return 'test_command'

            def test_command(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/b'

        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            responses=[
                httpretty.Response(body=json.dumps({'value': {'sessionId': 'session-1', 'capabilities': {}}})),
                httpretty.Response(body=json.dumps({'value': {'sessionId': 'session-2', 'capabilities': {}}})),
                httpretty.Response(body=json.dumps({'value': {'sessionId': 'session-3', 'capabilities': {}}})),
            ],
        )
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/session-1/path/to/custom/a'),
            body=json.dumps({'value': 'from-session-1'}),
        )
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/session-2/path/to/custom/b'),
            body=json.dumps({'value': 'from-session-2'}),
        )

        driver1 = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options(), extensions=[CustomURLCommandA])
        driver2 = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options(), extensions=[CustomURLCommandB])
        plain_driver = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options())

        assert not hasattr(WebDriver, 'test_command')
        assert not hasattr(plain_driver, 'test_command')
        assert 'test_command' not in plain_driver.command_executor._commands
        assert driver1.test_command() == 'from-session-1'
        assert driver2.test_command() == 'from-session-2'

        driver1.delete_extensions()
        assert not hasattr(driver1, 'test_command')
        assert driver2.test_command() == 'from-session-2'

        # Calling delete_extensions repeatedly is safe and does not raise.
        driver1.delete_extensions()
        driver2.delete_extensions()
        assert not hasattr(driver2, 'test_command')

    @httpretty.activate
    def test_delete_extensions_restores_overridden_builtin_method(self):
        class CustomStatusCommand(ExtensionBase):
            def method_name(self):
                return 'get_status'

            def get_status(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/custom/status'

        class CustomSettingsCommand(ExtensionBase):
            def method_name(self):
                return 'get_settings'

            def get_settings(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/custom/settings'

        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            responses=[
                httpretty.Response(body=json.dumps({'value': {'sessionId': 'session-1', 'capabilities': {}}})),
                httpretty.Response(body=json.dumps({'value': {'sessionId': 'session-2', 'capabilities': {}}})),
            ],
        )
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/session-1/custom/status'),
            body=json.dumps({'value': {'custom': True}}),
        )
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/session-1/custom/settings'),
            body=json.dumps({'value': {'customSetting': 1}}),
        )
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/status'),
            body=json.dumps({'value': {'ready': True}}),
        )
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/session-1/appium/settings'),
            body=json.dumps({'value': {'builtinSetting': 2}}),
        )
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/session-2/appium/settings'),
            body=json.dumps({'value': {'builtinSetting': 2}}),
        )

        driver1 = webdriver.Remote(
            SERVER_URL_BASE,
            options=UiAutomator2Options(),
            extensions=[CustomStatusCommand, CustomSettingsCommand],
        )
        driver2 = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options())

        assert driver1.get_status() == {'custom': True}
        assert driver1.get_settings() == {'customSetting': 1}
        assert driver2.get_status() == {'ready': True}
        assert driver2.get_settings() == {'builtinSetting': 2}

        driver1.delete_extensions()
        assert driver1.get_status() == {'ready': True}
        assert driver1.get_settings() == {'builtinSetting': 2}
        assert driver2.get_status() == {'ready': True}
        driver1.delete_extensions()

    @httpretty.activate
    def test_add_command_body(self):
        class CustomURLCommand(ExtensionBase):
            def method_name(self):
                return 'test_command'

            def test_command(self, argument):
                return self.execute(argument)['value']

            def add_command(self):
                return 'post', '/session/$sessionId/path/to/custom/url'

        driver = ios_w3c_driver_with_extensions([CustomURLCommand])
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/path/to/custom/url'),
            body=json.dumps({'value': {}}),
        )
        result = driver.test_command({'dummy': 'test argument'})
        assert result == {}

        d = get_httpretty_request_body(httpretty.last_request())

        assert d['dummy'] == 'test argument'
        driver.delete_extensions()

    @httpretty.activate
    def test_add_command_with_element_id(self):
        class CustomURLCommand(ExtensionBase):
            def method_name(self):
                return 'test_command'

            def test_command(self, element_id):
                return self.execute({'id': element_id})['value']

            def add_command(self):
                return 'GET', '/session/$sessionId/path/to/custom/$id/url'

        driver = ios_w3c_driver_with_extensions([CustomURLCommand])
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890/path/to/custom/element_id/url'),
            body=json.dumps({'value': {}}),
        )
        result = driver.test_command('element_id')
        assert result == {}
        driver.delete_extensions()

    @httpretty.activate
    def test_create_session_with_custom_connection(self):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body='{ "value": {"sessionId": "session-id", "capabilities": {"deviceName": "Android Emulator"}} }',
        )

        desired_caps = {
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
        }

        class CustomAppiumConnection(AppiumConnection):
            # To explicitly check if the given executor is used
            pass

        init_args_for_pool_manager = {'retries': urllib3.util.retry.Retry(total=3, connect=3, read=False)}
        custom_appium_connection = CustomAppiumConnection(
            remote_server_addr=SERVER_URL_BASE, init_args_for_pool_manager=init_args_for_pool_manager
        )

        driver = webdriver.Remote(custom_appium_connection, options=UiAutomator2Options().load_capabilities(desired_caps))

        request = httpretty.HTTPretty.latest_requests[0]
        assert request.headers['content-type'] == 'application/json;charset=UTF-8'
        assert request.headers['user-agent'].startswith('appium/')
        assert '(selenium/' in request.headers['user-agent']

        request_json = json.loads(httpretty.HTTPretty.latest_requests[0].body.decode('utf-8'))
        assert request_json.get('capabilities') is not None
        assert request_json['capabilities']['alwaysMatch'] == {
            'platformName': 'Android',
            'appium:deviceName': 'Android Emulator',
            'appium:app': 'path/to/app',
            'appium:automationName': 'UIAutomator2',
        }
        assert request_json.get('desiredCapabilities') is None
        assert driver.session_id == 'session-id'

        assert isinstance(driver.command_executor, CustomAppiumConnection)

    @httpretty.activate
    def test_create_session_with_custom_connection_with_keepalive(self):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body='{ "value": {"sessionId": "session-id", "capabilities": {"deviceName": "Android Emulator"}} }',
        )

        desired_caps = {
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
        }

        class CustomAppiumConnection(AppiumConnection):
            # To explicitly check if the given executor is used
            pass

        init_args_for_pool_manager = {'retries': urllib3.util.retry.Retry(total=3, connect=3, read=False)}
        custom_appium_connection = CustomAppiumConnection(
            # keep alive has different route to set init args for the pool manager
            keep_alive=True,
            remote_server_addr=SERVER_URL_BASE,
            init_args_for_pool_manager=init_args_for_pool_manager,
        )

        driver = webdriver.Remote(custom_appium_connection, options=UiAutomator2Options().load_capabilities(desired_caps))

        request = httpretty.HTTPretty.latest_requests[0]
        assert request.headers['content-type'] == 'application/json;charset=UTF-8'
        assert request.headers['user-agent'].startswith('appium/')
        assert '(selenium/' in request.headers['user-agent']

        request_json = json.loads(httpretty.HTTPretty.latest_requests[0].body.decode('utf-8'))
        assert request_json.get('capabilities') is not None
        assert request_json['capabilities']['alwaysMatch'] == {
            'platformName': 'Android',
            'appium:deviceName': 'Android Emulator',
            'appium:app': 'path/to/app',
            'appium:automationName': 'UIAutomator2',
        }
        assert request_json.get('desiredCapabilities') is None
        assert driver.session_id == 'session-id'

        assert isinstance(driver.command_executor, CustomAppiumConnection)

    @httpretty.activate
    def test_orientation_getter(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.GET, appium_command('/session/1234567890/orientation'), body='{"value": "LANDSCAPE"}')
        assert driver.orientation == 'LANDSCAPE'

    @httpretty.activate
    def test_orientation_setter(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/orientation'), body='{"value": ""}')

        driver.orientation = 'LANDSCAPE'

        assert get_httpretty_request_body(httpretty.last_request()) == {
            'orientation': 'LANDSCAPE',
        }

        driver.orientation = 'PORTRAIT'

        assert get_httpretty_request_body(httpretty.last_request()) == {
            'orientation': 'PORTRAIT',
        }

    @httpretty.activate
    def test_orientation_setter_normalizes_case(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/orientation'), body='{"value": ""}')

        driver.orientation = 'landscape'
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'orientation': 'LANDSCAPE',
        }

        driver.orientation = 'portrait'
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'orientation': 'PORTRAIT',
        }

    @httpretty.activate
    def test_orientation_setter_invalid(self):
        driver = android_w3c_driver()

        with pytest.raises(WebDriverException) as excinfo:
            driver.orientation = 'INVALID'

        assert "You can only set the orientation to 'LANDSCAPE' and 'PORTRAIT'" in str(excinfo.value)

    @httpretty.activate
    def test_extention_command_check(self):
        driver = android_w3c_driver()
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/execute/sync'), body='{"value": true}')
        assert (
            driver.execute_script(
                'mobile: startActivity',
                {'component': 'io.appium.android.apis/.accessibility.AccessibilityNodeProviderActivity'},
            )
            is True
        )
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'args': [{'component': 'io.appium.android.apis/.accessibility.AccessibilityNodeProviderActivity'}],
            'script': 'mobile: startActivity',
        }

    def test_get_client_config_and_connection_with_empty_config(self):
        command_executor, client_config = _get_remote_connection_and_client_config(
            command_executor='http://127.0.0.1:4723', client_config=None
        )

        assert isinstance(command_executor, AppiumConnection)
        assert command_executor._client_config == client_config
        assert isinstance(client_config, AppiumClientConfig)
        assert client_config.remote_server_addr == 'http://127.0.0.1:4723'

    def test_get_client_config_and_connection(self):
        command_executor, client_config = _get_remote_connection_and_client_config(
            command_executor='http://127.0.0.1:4723',
            client_config=AppiumClientConfig(remote_server_addr='http://127.0.0.1:4723/wd/hub'),
        )

        assert isinstance(command_executor, AppiumConnection)
        # the client config in the command_executor is the given client config.
        assert command_executor._client_config == client_config
        assert isinstance(client_config, AppiumClientConfig)
        assert client_config.remote_server_addr == 'http://127.0.0.1:4723/wd/hub'

    def test_get_client_config_and_connection_custom_appium_connection(self):
        c_config = AppiumClientConfig(remote_server_addr='http://127.0.0.1:4723')
        appium_connection = AppiumConnection(client_config=c_config)

        command_executor, client_config = _get_remote_connection_and_client_config(
            command_executor=appium_connection, client_config=AppiumClientConfig(remote_server_addr='http://127.0.0.1:4723')
        )

        assert isinstance(command_executor, AppiumConnection)
        # client config already defined in the command_executor will be used.
        assert command_executor._client_config != client_config
        assert client_config is None


class SubWebDriver(WebDriver):
    def __init__(self, command_executor, options=None):
        super().__init__(
            command_executor=command_executor,
            options=options,
        )


class SubSubWebDriver(SubWebDriver):
    def __init__(self, command_executor, options=None):
        super().__init__(
            command_executor=command_executor,
            options=options,
        )


class TestSubModuleWebDriver:
    def android_w3c_driver(self, driver_class):
        response_body_json = json.dumps(
            {
                'sessionId': '1234567890',
                'capabilities': {
                    'platform': 'LINUX',
                    'desired': {
                        'platformName': 'Android',
                        'automationName': 'uiautomator2',
                        'platformVersion': '7.1.1',
                        'deviceName': 'Android Emulator',
                        'app': '/test/apps/ApiDemos-debug.apk',
                    },
                    'platformName': 'Android',
                    'automationName': 'uiautomator2',
                    'platformVersion': '7.1.1',
                    'deviceName': 'emulator-5554',
                    'app': '/test/apps/ApiDemos-debug.apk',
                    'deviceUDID': 'emulator-5554',
                    'appPackage': 'io.appium.android.apis',
                    'appWaitPackage': 'io.appium.android.apis',
                    'appActivity': 'io.appium.android.apis.ApiDemos',
                    'appWaitActivity': 'io.appium.android.apis.ApiDemos',
                },
            }
        )

        httpretty.register_uri(httpretty.POST, appium_command('/session'), body=response_body_json)

        desired_caps = {
            'platformName': 'Android',
            'deviceName': 'Android Emulator',
            'app': 'path/to/app',
            'automationName': 'UIAutomator2',
        }

        driver = driver_class(SERVER_URL_BASE, options=UiAutomator2Options().load_capabilities(desired_caps))
        return driver

    @httpretty.activate
    def test_clipboard_with_subclass(self):
        driver = self.android_w3c_driver(SubWebDriver)
        httpretty.register_uri(httpretty.GET, appium_command('/session/1234567890/context'), body='{"value": "NATIVE"}')
        assert driver.current_context == 'NATIVE'

    @httpretty.activate
    def test_clipboard_with_subsubclass(self):
        driver = self.android_w3c_driver(SubSubWebDriver)
        httpretty.register_uri(httpretty.GET, appium_command('/session/1234567890/context'), body='{"value": "NATIVE"}')
        assert driver.current_context == 'NATIVE'

    @httpretty.activate
    def test_compare_commands(self):
        driver_base = android_w3c_driver()
        driver_sub = self.android_w3c_driver(SubWebDriver)
        driver_subsub = self.android_w3c_driver(SubSubWebDriver)

        assert len(driver_base.command_executor._commands) == len(driver_sub.command_executor._commands)
        assert len(driver_base.command_executor._commands) == len(driver_subsub.command_executor._commands)

    @httpretty.activate
    def test_extension_rejects_property_override_before_session_start(self):
        class OrientationOverrideExtension(ExtensionBase):
            def method_name(self):
                return 'orientation'

            def orientation(self):
                return 'CUSTOM'

            def add_command(self):
                return ('get', '/session/$sessionId/custom_orientation')

        httpretty.register_uri(httpretty.POST, appium_command('/session'), body='{"sessionId": "123", "capabilities": {}}')
        with pytest.raises(ValueError, match='cannot override property'):
            webdriver.Remote(
                SERVER_URL_BASE,
                options=UiAutomator2Options(),
                extensions=[OrientationOverrideExtension],
            )
        assert len(httpretty.latest_requests()) == 0

    @httpretty.activate
    def test_extension_rejects_instance_attribute_collision(self):
        class ValidExtension(ExtensionBase):
            def method_name(self):
                return 'valid_ext'

            def valid_ext(self):
                return self.execute()['value']

            def add_command(self):
                return ('get', '/session/$sessionId/valid_ext')

        class SessionIdCollisionExtension(ExtensionBase):
            def method_name(self):
                return 'session_id'

            def session_id(self):
                return self.execute()['value']

            def add_command(self):
                return ('get', '/session/$sessionId/custom_session_id')

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session'),
            body=json.dumps({'sessionId': 'new-session-123', 'capabilities': {'platformName': 'Android'}}),
        )
        httpretty.register_uri(
            httpretty.DELETE,
            appium_command('/session/new-session-123'),
            body='{"value": null}',
        )

        # Normal constructor cleans up the newly created session before raising.
        with pytest.raises(ValueError, match='cannot override instance attribute'):
            webdriver.Remote(
                SERVER_URL_BASE,
                options=UiAutomator2Options(),
                extensions=[ValidExtension, SessionIdCollisionExtension],
            )
        delete_requests = [r for r in httpretty.latest_requests() if r.method == 'DELETE']
        assert len(delete_requests) == 1
        assert delete_requests[0].path.endswith('/session/new-session-123')

        # attach_to() leaves the pre-existing session running when rejecting.
        httpretty.reset()
        with pytest.raises(ValueError, match='cannot override instance attribute'):
            webdriver.Remote.attach_to(
                'existing-session',
                SERVER_URL_BASE,
                extensions=[ValidExtension, SessionIdCollisionExtension],
            )
        assert len(httpretty.latest_requests()) == 0

    @httpretty.activate
    def test_delete_extensions_preserves_commands_on_shared_connection(self):
        class PingAExtension(ExtensionBase):
            def method_name(self):
                return 'ping'

            def ping(self):
                return self.execute()['value']

            def add_command(self):
                return ('get', '/session/$sessionId/a')

        class PingBExtension(ExtensionBase):
            def method_name(self):
                return 'ping'

            def ping(self):
                return self.execute()['value']

            def add_command(self):
                return ('get', '/session/$sessionId/b')

        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/one/a'),
            body='{"value": "from-a"}',
        )
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/two/b'),
            body='{"value": "from-b"}',
        )
        httpretty.register_uri(
            httpretty.DELETE,
            appium_command('/session/one'),
            body='{"value": null}',
        )
        httpretty.register_uri(
            httpretty.DELETE,
            appium_command('/session/two'),
            body='{"value": null}',
        )
        shared_conn = AppiumConnection(client_config=AppiumClientConfig(remote_server_addr=SERVER_URL_BASE))
        d1 = webdriver.Remote.attach_to('one', shared_conn, extensions=[PingAExtension])
        d2 = webdriver.Remote.attach_to('two', shared_conn, extensions=[PingBExtension])

        assert d1.ping() == 'from-a'
        assert d2.ping() == 'from-b'

        d1.delete_extensions()
        assert not hasattr(d1, 'ping')
        assert d2.ping() == 'from-b'
        d2.delete_extensions()

        # quit() also removes per-driver extension keys on a shared connection.
        base_command_count = len(shared_conn._commands)
        q1 = webdriver.Remote.attach_to('one', shared_conn, extensions=[PingAExtension])
        q2 = webdriver.Remote.attach_to('two', shared_conn, extensions=[PingBExtension])
        assert len(shared_conn._commands) == base_command_count + 2
        q1.quit()
        assert len(shared_conn._commands) == base_command_count + 1
        assert q2.ping() == 'from-b'
        q2.quit()
        assert len(shared_conn._commands) == base_command_count

    @httpretty.activate
    def test_concurrent_extension_initialization_preserves_routes_on_shared_connection(self):
        a_paused = threading.Event()
        b_finished = threading.Event()

        class PingAExtension(ExtensionBase):
            def method_name(self):
                return 'ping'

            def ping(self):
                return self.execute()['value']

            def add_command(self):
                a_paused.set()
                assert b_finished.wait(timeout=5)
                return ('get', '/session/$sessionId/a')

        class PingBExtension(ExtensionBase):
            def method_name(self):
                return 'ping'

            def ping(self):
                return self.execute()['value']

            def add_command(self):
                return ('get', '/session/$sessionId/b')

        httpretty.register_uri(httpretty.GET, appium_command('/session/one/a'), body='{"value": "from-a"}')
        httpretty.register_uri(httpretty.GET, appium_command('/session/two/b'), body='{"value": "from-b"}')

        shared_conn = AppiumConnection(client_config=AppiumClientConfig(remote_server_addr=SERVER_URL_BASE))
        commands = shared_conn._commands
        holder: dict[str, object] = {}

        def init_a() -> None:
            try:
                holder['driver'] = webdriver.Remote.attach_to('one', shared_conn, extensions=[PingAExtension])
            except Exception as exc:
                holder['error'] = exc

        thread_a = threading.Thread(target=init_a)
        thread_a.start()
        assert a_paused.wait(timeout=5)

        d2 = webdriver.Remote.attach_to('two', shared_conn, extensions=[PingBExtension])
        assert d2.ping() == 'from-b'

        b_finished.set()
        thread_a.join(timeout=5)
        assert 'error' not in holder
        d1 = holder['driver']

        assert d1.ping() == 'from-a'
        assert d2.ping() == 'from-b'
        assert shared_conn._commands is commands
        d1.delete_extensions()
        d2.delete_extensions()

    @httpretty.activate
    def test_partial_extension_registration_failure_cleans_up_command_keys(self):
        class ValidExtension(ExtensionBase):
            def method_name(self):
                return 'valid_ext'

            def valid_ext(self):
                return self.execute()['value']

            def add_command(self):
                return ('get', '/session/$sessionId/valid_ext')

        class BrokenExtension(ExtensionBase):
            def method_name(self):
                return 'broken_ext'

            def broken_ext(self):
                return self.execute()['value']

            def add_command(self):
                raise ValueError('broken extension')

        shared_conn = AppiumConnection(client_config=AppiumClientConfig(remote_server_addr=SERVER_URL_BASE))
        # Seed built-in Appium commands on the shared connection first so we can verify
        # exact command-table size stability across repeated failed extension attempts.
        webdriver.Remote.attach_to('seed', shared_conn)
        base_command_count = len(shared_conn._commands)

        for _ in range(3):
            with pytest.raises(ValueError, match='broken extension'):
                webdriver.Remote.attach_to('existing', shared_conn, extensions=[ValidExtension, BrokenExtension])
            assert len(shared_conn._commands) == base_command_count
            assert not any(k.startswith('__appium_ext_') for k in shared_conn._commands)
        assert len(httpretty.latest_requests()) == 0

        class FailingAfterInsertConnection(AppiumConnection):
            def add_command(self, name: str, method: str, url: str) -> None:
                super().add_command(name, method, url)
                if name.startswith('__appium_ext_'):
                    raise RuntimeError('post-insert failure')

        failing_conn = FailingAfterInsertConnection(client_config=AppiumClientConfig(remote_server_addr=SERVER_URL_BASE))
        webdriver.Remote.attach_to('seed-post-insert', failing_conn)
        failing_base_count = len(failing_conn._commands)
        for _ in range(3):
            with pytest.raises(RuntimeError, match='post-insert failure'):
                webdriver.Remote.attach_to('existing', failing_conn, extensions=[ValidExtension])
            assert len(failing_conn._commands) == failing_base_count
            assert not any(k.startswith('__appium_ext_') for k in failing_conn._commands)

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session'),
            body=json.dumps({'sessionId': 'new-partial', 'capabilities': {'platformName': 'Android'}}),
        )
        httpretty.register_uri(
            httpretty.DELETE,
            appium_command('/session/new-partial'),
            body='{"value": null}',
        )
        with pytest.raises(ValueError, match='broken extension'):
            webdriver.Remote(
                shared_conn,
                options=UiAutomator2Options(),
                extensions=[ValidExtension, BrokenExtension],
            )
        assert len(shared_conn._commands) == base_command_count
        assert not any(k.startswith('__appium_ext_') for k in shared_conn._commands)
        assert [r.path for r in httpretty.latest_requests() if r.method == 'DELETE'] == ['/session/new-partial']
