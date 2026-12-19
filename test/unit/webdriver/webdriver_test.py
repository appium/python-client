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
from unittest.mock import patch

import httpretty
import pytest
import urllib3
from selenium.common.exceptions import InvalidArgumentException, WebDriverException
from selenium.webdriver.common.by import By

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
        endpoint = SERVER_URL_BASE if path is None else f'http://localhost2:4800{path}'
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
    def test_add_command_per_driver(self):
        class CustomURLCommand(ExtensionBase):
            def method_name(self):
                return 'test_command'

            def test_command(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/url'

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session'),
            responses=[
                httpretty.Response(body=json.dumps({'sessionId': session_id, 'capabilities': {}}))
                for session_id in ('session-a', 'session-b', 'session-c')
            ],
        )
        for session_id in ('session-a', 'session-b'):
            httpretty.register_uri(
                httpretty.GET,
                appium_command(f'/session/{session_id}/path/to/custom/url'),
                body=json.dumps({'value': session_id}),
            )

        driver_a = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options(), extensions=[CustomURLCommand])
        driver_b = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options(), extensions=[CustomURLCommand])
        driver_without_extensions = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options())

        # each driver calls the command on its own session
        assert driver_a.test_command() == 'session-a'
        assert driver_b.test_command() == 'session-b'
        assert not hasattr(driver_without_extensions, 'test_command')
        assert not hasattr(WebDriver, 'test_command')

        # deleting the extensions of one driver keeps the other driver's ones
        driver_a.delete_extensions()
        assert not hasattr(driver_a, 'test_command')
        assert driver_b.test_command() == 'session-b'

    @httpretty.activate
    def test_delete_extensions_keeps_overridden_method(self):
        class CustomStatusCommand(ExtensionBase):
            def method_name(self):
                return 'get_status'

            def get_status(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/status'

        driver = ios_w3c_driver_with_extensions([CustomStatusCommand])
        other_driver = ios_w3c_driver()
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890/path/to/custom/status'),
            body=json.dumps({'value': 'custom status'}),
        )
        httpretty.register_uri(httpretty.GET, appium_command('/status'), body=json.dumps({'value': {'ready': True}}))

        assert driver.get_status() == 'custom status'
        assert other_driver.get_status() == {'ready': True}

        driver.delete_extensions()
        assert driver.get_status() == {'ready': True}
        assert other_driver.get_status() == {'ready': True}

    @httpretty.activate
    def test_delete_extensions_restores_overridden_command_route(self):
        class CustomRefreshCommand(ExtensionBase):
            def method_name(self):
                return 'refresh'

            def refresh(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/refresh'

        driver = ios_w3c_driver_with_extensions([CustomRefreshCommand])
        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890/path/to/custom/refresh'),
            body=json.dumps({'value': 'custom refresh'}),
        )
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/refresh'), body=json.dumps({'value': None}))

        assert driver.refresh() == 'custom refresh'

        driver.delete_extensions()
        driver.refresh()
        assert httpretty.last_request().method == 'POST'
        assert httpretty.last_request().path.endswith('/session/1234567890/refresh')

    @httpretty.activate
    def test_overridden_command_routes_are_isolated_per_driver(self):
        class CustomRefreshCommand(ExtensionBase):
            def method_name(self):
                return 'refresh'

            def refresh(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/refresh'

        session_ids = ('session-a', 'session-b', 'session-c')
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session'),
            responses=[
                httpretty.Response(body=json.dumps({'sessionId': session_id, 'capabilities': {}})) for session_id in session_ids
            ],
        )
        for session_id in session_ids:
            httpretty.register_uri(
                httpretty.GET,
                appium_command(f'/session/{session_id}/path/to/custom/refresh'),
                body=json.dumps({'value': 'custom refresh'}),
            )
            httpretty.register_uri(
                httpretty.POST, appium_command(f'/session/{session_id}/refresh'), body=json.dumps({'value': None})
            )

        driver_a = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options(), extensions=[CustomRefreshCommand])
        driver_b = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options(), extensions=[CustomRefreshCommand])
        driver_c = webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options())

        def assert_refresh_route(driver, method, path):
            driver.refresh()
            assert (httpretty.last_request().method, httpretty.last_request().path) == (method, path)

        assert_refresh_route(driver_a, 'GET', '/session/session-a/path/to/custom/refresh')
        assert_refresh_route(driver_b, 'GET', '/session/session-b/path/to/custom/refresh')
        assert_refresh_route(driver_c, 'POST', '/session/session-c/refresh')

        driver_a.delete_extensions()
        assert_refresh_route(driver_a, 'POST', '/session/session-a/refresh')
        assert_refresh_route(driver_b, 'GET', '/session/session-b/path/to/custom/refresh')
        assert_refresh_route(driver_c, 'POST', '/session/session-c/refresh')

        driver_b.delete_extensions()
        assert_refresh_route(driver_a, 'POST', '/session/session-a/refresh')
        assert_refresh_route(driver_b, 'POST', '/session/session-b/refresh')
        assert_refresh_route(driver_c, 'POST', '/session/session-c/refresh')

    @httpretty.activate
    def test_extension_is_constructed_once_after_the_session_starts(self):
        capabilities_seen_by_extensions = []

        class SessionAwareCommand(ExtensionBase):
            def __init__(self, execute):
                super().__init__(execute)
                capabilities_seen_by_extensions.append(execute(MobileCommand.GET_CAPABILITIES, {})['value'])

            def method_name(self):
                return 'test_command'

            def test_command(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/url'

        httpretty.register_uri(
            httpretty.GET, appium_command('/session/1234567890'), body=json.dumps({'value': {'platformName': 'iOS'}})
        )

        driver = ios_w3c_driver_with_extensions([SessionAwareCommand])
        driver.delete_extensions()

        assert capabilities_seen_by_extensions == [{'platformName': 'iOS'}]

    @httpretty.activate
    def test_extension_named_like_a_property_is_rejected(self):
        class CustomOrientationCommand(ExtensionBase):
            def method_name(self):
                return 'orientation'

            def orientation(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/orientation'

        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps({'sessionId': '1234567890', 'capabilities': {}}),
        )
        httpretty.register_uri(httpretty.DELETE, appium_command('/session/1234567890'), body=json.dumps({'value': None}))

        with pytest.raises(ValueError, match="'orientation' clashes with a property"):
            webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options(), extensions=[CustomOrientationCommand])
        # the session that the driver has just created is not left running
        assert httpretty.last_request().method == 'DELETE'
        assert httpretty.last_request().path == '/session/1234567890'

        # a session the driver is attached to is shared, so it is not ended
        requests_before_attach = len(httpretty.latest_requests())
        with pytest.raises(ValueError, match="'orientation' clashes with a property"):
            WebDriver.attach_to('1234567890', SERVER_URL_BASE, extensions=[CustomOrientationCommand])
        assert len(httpretty.latest_requests()) == requests_before_attach

    @pytest.mark.parametrize('attribute_name', ['session_id', 'command_executor'])
    @httpretty.activate
    def test_extension_named_like_a_driver_attribute_is_rejected(self, attribute_name):
        class CustomCommand(ExtensionBase):
            def method_name(self):
                return attribute_name

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/url'

        setattr(CustomCommand, attribute_name, lambda self: self.execute()['value'])
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}/session',
            body=json.dumps({'sessionId': '1234567890', 'capabilities': {}}),
        )
        httpretty.register_uri(httpretty.DELETE, appium_command('/session/1234567890'), body=json.dumps({'value': None}))

        with pytest.raises(ValueError, match=f"'{attribute_name}' clashes with"):
            webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options(), extensions=[CustomCommand])
        # the driver's own attributes are intact, so it can still end the session it has just created
        assert httpretty.last_request().method == 'DELETE'
        assert httpretty.last_request().path == '/session/1234567890'

    @httpretty.activate
    def test_delete_extensions_removes_added_command_routes(self):
        class CustomURLCommand(ExtensionBase):
            def method_name(self):
                return 'test_command'

            def test_command(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/url'

        httpretty.register_uri(
            httpretty.GET,
            appium_command('/session/1234567890/path/to/custom/url'),
            body=json.dumps({'value': 'custom value'}),
        )

        driver = ios_w3c_driver_with_extensions([CustomURLCommand])
        assert driver.execute('test_command', {})['value'] == 'custom value'

        driver.delete_extensions()
        with pytest.raises(AssertionError, match='Unrecognised command test_command'):
            driver.execute('test_command', {})

    @httpretty.activate
    def test_command_routes_are_isolated_on_a_shared_connection(self):
        class CustomRefreshCommand(ExtensionBase):
            def method_name(self):
                return 'refresh'

            def refresh(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/custom/refresh'

        class OtherRefreshCommand(CustomRefreshCommand):
            def add_command(self):
                return 'get', '/session/$sessionId/path/to/other/refresh'

        for session_id in ('session-a', 'session-b', 'session-c'):
            for name in ('custom', 'other'):
                httpretty.register_uri(
                    httpretty.GET,
                    appium_command(f'/session/{session_id}/path/to/{name}/refresh'),
                    body=json.dumps({'value': name}),
                )
            httpretty.register_uri(
                httpretty.POST, appium_command(f'/session/{session_id}/refresh'), body=json.dumps({'value': None})
            )

        connection = AppiumConnection(SERVER_URL_BASE)
        driver_a = WebDriver.attach_to('session-a', connection, extensions=[CustomRefreshCommand])
        driver_b = WebDriver.attach_to('session-b', connection, extensions=[OtherRefreshCommand])
        driver_c = WebDriver.attach_to('session-c', connection)

        def assert_refresh_route(driver, method, path):
            driver.refresh()
            assert (httpretty.last_request().method, httpretty.last_request().path) == (method, path)

        assert_refresh_route(driver_a, 'GET', '/session/session-a/path/to/custom/refresh')
        assert_refresh_route(driver_b, 'GET', '/session/session-b/path/to/other/refresh')
        assert_refresh_route(driver_c, 'POST', '/session/session-c/refresh')

        driver_a.delete_extensions()
        assert_refresh_route(driver_a, 'POST', '/session/session-a/refresh')
        assert_refresh_route(driver_b, 'GET', '/session/session-b/path/to/other/refresh')
        assert_refresh_route(driver_c, 'POST', '/session/session-c/refresh')

    @httpretty.activate
    def test_extension_can_use_an_earlier_one_in_its_constructor(self):
        values_seen_by_second = []

        class FirstCommand(ExtensionBase):
            def method_name(self):
                return 'first_command'

            def first_command(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/first'

        class SecondCommand(ExtensionBase):
            def __init__(self, execute):
                super().__init__(execute)
                values_seen_by_second.append(execute('first_command', {})['value'])

            def method_name(self):
                return 'second_command'

            def second_command(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/second'

        for name in ('first', 'second'):
            httpretty.register_uri(
                httpretty.GET, appium_command(f'/session/1234567890/path/to/{name}'), body=json.dumps({'value': name})
            )

        driver = ios_w3c_driver_with_extensions([FirstCommand, SecondCommand])
        assert values_seen_by_second == ['first']
        assert driver.first_command() == 'first'
        assert driver.second_command() == 'second'

    @httpretty.activate
    def test_failing_extension_removes_the_earlier_ones(self):
        drivers = []

        class FirstCommand(ExtensionBase):
            def __init__(self, execute):
                super().__init__(execute)
                drivers.append(execute.__self__)

            def method_name(self):
                return 'first_command'

            def first_command(self):
                return self.execute()['value']

            def add_command(self):
                return 'get', '/session/$sessionId/path/to/first'

        class FailingCommand(ExtensionBase):
            def __init__(self, execute):
                raise RuntimeError('broken extension')

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session'),
            body=json.dumps({'sessionId': '1234567890', 'capabilities': {}}),
        )
        httpretty.register_uri(httpretty.DELETE, appium_command('/session/1234567890'), body=json.dumps({'value': None}))
        extensions = [FirstCommand, FailingCommand]

        with pytest.raises(RuntimeError, match='broken extension'):
            webdriver.Remote(SERVER_URL_BASE, options=UiAutomator2Options(), extensions=extensions)
        # the session that the driver has just created is not left running
        assert httpretty.last_request().method == 'DELETE'
        assert httpretty.last_request().path == '/session/1234567890'

        # a session the driver is attached to is shared, so it is not ended
        requests_before_attach = len(httpretty.latest_requests())
        with pytest.raises(RuntimeError, match='broken extension'):
            WebDriver.attach_to('1234567890', SERVER_URL_BASE, extensions=extensions)
        assert len(httpretty.latest_requests()) == requests_before_attach

        assert len(drivers) == 2
        for driver in drivers:
            assert not hasattr(driver, 'first_command')
            with pytest.raises(AssertionError, match='Unrecognised command first_command'):
                driver.execute('first_command', {})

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
