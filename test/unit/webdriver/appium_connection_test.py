import inspect
import ssl
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from typing import get_type_hints
from unittest.mock import patch
from urllib import parse

from selenium.webdriver.common.proxy import Proxy, ProxyType
from selenium.webdriver.remote.client_config import AuthType, ClientConfig
from selenium.webdriver.remote.remote_connection import RemoteConnection

from appium.webdriver import appium_connection
from appium.webdriver.client_config import AppiumClientConfig

_OPAQUE_SIGNATURE = inspect.signature(lambda *args, **kwargs: None)


class _KeywordMixin(RemoteConnection):
    def __init__(self, **kwargs):
        self.options = kwargs
        super().__init__(**kwargs)


class _KeywordConnection(appium_connection.AppiumConnection, _KeywordMixin):
    pass


class AppiumConnectionTest(unittest.TestCase):
    def tearDown(self):
        appium_connection.AppiumConnection.extra_headers = {}

    def test_get_remote_connection_headers(self):
        headers = appium_connection.AppiumConnection.get_remote_connection_headers(
            parse.urlparse('http://http://127.0.0.1:4723/session')
        )
        self.assertIsNotNone(headers.get('X-Idempotency-Key'))

        headers = appium_connection.AppiumConnection.get_remote_connection_headers(
            parse.urlparse('http://http://127.0.0.1:4723/session/session_id')
        )
        self.assertIsNone(headers.get('X-Idempotency-Key'))

        appium_connection.AppiumConnection.extra_headers = {'custom': 'header'}

        headers = appium_connection.AppiumConnection.get_remote_connection_headers(
            parse.urlparse('http://http://127.0.0.1:4723/session')
        )
        self.assertIsNotNone(headers.get('X-Idempotency-Key'))
        self.assertEqual(headers.get('custom'), 'header')

        headers = appium_connection.AppiumConnection.get_remote_connection_headers(
            parse.urlparse('http://http://127.0.0.1:4723/session/session_id')
        )
        self.assertIsNone(headers.get('X-Idempotency-Key'))
        self.assertEqual(headers.get('custom'), 'header')

    def test_concurrent_new_sessions_get_distinct_idempotency_keys(self):
        barrier = threading.Barrier(2)

        def base_headers(cls, parsed_url, keep_alive=True):
            barrier.wait(timeout=2)
            return {}

        appium_connection.AppiumConnection.extra_headers = {}
        with (
            patch.object(
                appium_connection.RemoteConnection,
                'get_remote_connection_headers',
                new=classmethod(base_headers),
            ),
            ThreadPoolExecutor(max_workers=2) as pool,
        ):
            results = list(
                pool.map(
                    lambda _: appium_connection.AppiumConnection.get_remote_connection_headers(
                        parse.urlparse('http://127.0.0.1:4723/session')
                    ),
                    range(2),
                )
            )

        keys = [headers['X-Idempotency-Key'] for headers in results]
        self.assertEqual(len(set(keys)), 2)

    def test_remove_headers_case_insensitive(self):
        for h in ['X-Idempotency-Key', 'X-idempotency-Key', 'x-idempotency-key']:
            appium_connection.AppiumConnection.extra_headers = {h: 'value'}
            headers = appium_connection.AppiumConnection.get_remote_connection_headers(
                parse.urlparse('http://http://127.0.0.1:4723/session/session_id')
            )
            self.assertNotIn('x-idempotency-key', {k.lower() for k in headers})

    def test_idempotency_key_is_not_stored_on_the_class(self):
        first = appium_connection.AppiumConnection.get_remote_connection_headers(
            parse.urlparse('http://127.0.0.1:4723/session')
        )
        second = appium_connection.AppiumConnection.get_remote_connection_headers(
            parse.urlparse('http://127.0.0.1:4723/session')
        )
        self.assertNotEqual(first['X-Idempotency-Key'], second['X-Idempotency-Key'])
        self.assertEqual(appium_connection.AppiumConnection.extra_headers, {})

    def test_connection_uses_its_client_config_headers(self):
        connection = appium_connection.AppiumConnection(
            client_config=AppiumClientConfig(
                remote_server_addr='http://127.0.0.1:4723',
                extra_headers={'X-Tenant': 'team-a'},
                user_agent='my-agent/1.0',
            )
        )

        headers = connection.get_remote_connection_headers(parse.urlparse('http://127.0.0.1:4723/session'))
        self.assertEqual(headers.get('X-Tenant'), 'team-a')
        self.assertEqual(headers.get('User-Agent'), 'my-agent/1.0')
        self.assertIsNotNone(headers.get('X-Idempotency-Key'))

        headers = connection.get_remote_connection_headers(parse.urlparse('http://127.0.0.1:4723/session/session_id'))
        self.assertEqual(headers.get('X-Tenant'), 'team-a')
        self.assertIsNone(headers.get('X-Idempotency-Key'))

    def test_connection_keeps_appium_user_agent_by_default(self):
        connection = appium_connection.AppiumConnection(
            client_config=AppiumClientConfig(remote_server_addr='http://127.0.0.1:4723')
        )

        headers = connection.get_remote_connection_headers(parse.urlparse('http://127.0.0.1:4723/session'))
        self.assertTrue(headers.get('User-Agent', '').startswith(appium_connection.PREFIX_HEADER))

    def test_connection_exposes_selenium_signature(self):
        self.assertEqual(inspect.signature(appium_connection.AppiumConnection), inspect.signature(RemoteConnection))

    def test_connection_exposes_selenium_type_hints(self):
        self.assertEqual(get_type_hints(appium_connection.AppiumConnection.__init__), get_type_hints(RemoteConnection.__init__))

    def test_rejects_invalid_constructor_arguments(self):
        url = 'http://localhost:4723/'
        for option in ('remote_server_addr', 'unknown_option'):
            with self.subTest(option=option), self.assertRaisesRegex(TypeError, rf'AppiumConnection\.__init__\(\).*{option}'):
                appium_connection.AppiumConnection(url, **{option: url})

    def test_forwards_new_selenium_options(self):
        class FutureConnection:
            def __init__(self, remote_server_addr, *, new_option=False):
                self.received = (remote_server_addr, new_option)

        with (
            patch.object(appium_connection, '_CONNECTION_SIGNATURE', inspect.signature(FutureConnection)),
            patch.object(RemoteConnection, '__init__', FutureConnection.__init__),
        ):
            connection = appium_connection.AppiumConnection('http://localhost:4723/', new_option=True)

        self.assertEqual(connection.received, ('http://localhost:4723', True))

    def test_normalizes_before_forwarding_through_mixin(self):
        class Mixin(RemoteConnection):
            def __init__(self, *args, **kwargs):
                self.called = True
                super().__init__(*args, **kwargs)

        class Connection(appium_connection.AppiumConnection, Mixin):
            pass

        url = 'http://localhost:4723/'
        config = ClientConfig(url)
        for connection in (Connection(url), Connection(client_config=config)):
            self.assertTrue(connection.called)
            self.assertEqual(connection.client_config.remote_server_addr, 'http://localhost:4723')
        self.assertEqual(config.remote_server_addr, url)

    def test_preserves_keywords_for_forwarding_mixin(self):
        url = 'http://localhost:4723/'
        for connection in (_KeywordConnection(remote_server_addr=url, keep_alive=False), _KeywordConnection(url, False)):
            self.assertEqual(connection.client_config.remote_server_addr, 'http://localhost:4723')
            self.assertFalse(connection.client_config.keep_alive)
            self.assertIn('client_config', connection.options)

    def test_normalizes_with_instrumented_selenium_constructor(self):
        original = RemoteConnection.__init__

        def wrapped(self, *args, **kwargs):
            original(self, *args, **kwargs)

        with patch.object(RemoteConnection, '__init__', wrapped):
            connection = appium_connection.AppiumConnection(remote_server_addr='http://localhost:4723/')

        self.assertEqual(connection.client_config.remote_server_addr, 'http://localhost:4723')

    def test_wrapper_exposing_only_the_address_normalizes_client_config(self):
        original = RemoteConnection.__init__

        def wrapped(self, remote_server_addr=None, *args, **kwargs):
            original(self, remote_server_addr, *args, **kwargs)

        signature = inspect.signature(lambda remote_server_addr=None, *args, **kwargs: None)
        config = ClientConfig('http://localhost:4723/')
        with (
            patch.object(appium_connection, '_CONNECTION_SIGNATURE', signature),
            patch.object(RemoteConnection, '__init__', wrapped),
        ):
            connection = appium_connection.AppiumConnection(client_config=config)

        self.assertEqual(connection.client_config.remote_server_addr, 'http://localhost:4723')
        self.assertEqual(config.remote_server_addr, 'http://localhost:4723/')

    def test_opaque_wrapper_names_constructor_for_duplicate_arguments(self):
        url = 'http://localhost:4723/'
        with patch.object(appium_connection, '_CONNECTION_SIGNATURE', _OPAQUE_SIGNATURE):
            with self.assertRaisesRegex(TypeError, r'AppiumConnection\.__init__\(\).*remote_server_addr'):
                _KeywordConnection(url, remote_server_addr=url)
            with self.assertRaisesRegex(TypeError, r'AppiumConnection\.__init__\(\).*keep_alive'):
                _KeywordConnection(url, False, keep_alive=True)

    def test_normalizes_when_instrumentation_hides_signature_before_import(self):
        url = 'http://localhost:4723/'
        config = ClientConfig(url)

        with patch.object(appium_connection, '_CONNECTION_SIGNATURE', _OPAQUE_SIGNATURE):
            connection = _KeywordConnection(url, False)
            self.assertFalse(connection.client_config.keep_alive)
            connections = (
                connection,
                appium_connection.AppiumConnection(url),
                appium_connection.AppiumConnection(remote_server_addr=url),
                appium_connection.AppiumConnection(client_config=config),
                appium_connection.AppiumConnection(None, True, False, False, None, config),
            )
        for connection in connections:
            self.assertEqual(connection.client_config.remote_server_addr, 'http://localhost:4723')
        self.assertEqual(config.remote_server_addr, url)

    def test_opaque_wrapper_forwards_additional_positional_options(self):
        options = (True, False, False, None, None, 'extra/')

        def wrapped(self, *args, **kwargs):
            self.received = args, kwargs

        with (
            patch.object(appium_connection, '_CONNECTION_SIGNATURE', _OPAQUE_SIGNATURE),
            patch.object(RemoteConnection, '__init__', wrapped),
        ):
            connection = appium_connection.AppiumConnection('http://localhost:4723/', *options)

        self.assertEqual(connection.received, (('http://localhost:4723', *options), {}))

    def test_trailing_slash_is_dropped_for_every_call_form(self):
        url = 'http://127.0.0.1:4723/wd/hub/'
        pool_args = {'init_args_for_pool_manager': {'retries': False}}

        class CustomConnection(appium_connection.AppiumConnection):
            def __init__(self, token, server_url):
                super().__init__(server_url, ignore_proxy=True)
                self.token = token

        connections = {
            'keyword': appium_connection.AppiumConnection(remote_server_addr=url),
            'positional': appium_connection.AppiumConnection(url, False, True, True, pool_args),
            'config': appium_connection.AppiumConnection(client_config=ClientConfig(url)),
            'positional config': appium_connection.AppiumConnection(None, True, False, False, None, ClientConfig(url)),
            'subclass': CustomConnection('token', url),
        }
        for name, connection in connections.items():
            with self.subTest(name):
                self.assertEqual(connection.client_config.remote_server_addr, 'http://127.0.0.1:4723/wd/hub')

        positional = connections['positional'].client_config
        self.assertFalse(positional.keep_alive)
        self.assertTrue(positional.ignore_certificates)
        self.assertEqual(positional.init_args_for_pool_manager, pool_args)
        self.assertEqual(connections['subclass'].token, 'token')

    def test_client_config_with_trailing_slash_is_copied_with_its_state(self):
        # An SSL context cannot be deep copied or pickled
        ssl_context = ssl.create_default_context()
        config = AppiumClientConfig(
            remote_server_addr='https://127.0.0.1:4723',
            direct_connection=True,
            keep_alive=False,
            proxy=Proxy({'proxyType': ProxyType.MANUAL, 'sslProxy': 'http://proxy:8080'}),
            init_args_for_pool_manager={'init_args_for_pool_manager': {'ssl_context': ssl_context}},
            timeout=300,
            ca_certs='/path/to/ca.pem',
            auth_type=AuthType.BEARER,
            token='secret',
            extra_headers={'X-Tenant': 'team-a'},
        )
        # The setter keeps the slash, so the connection has to drop it.
        config.remote_server_addr = 'https://127.0.0.1:4723/'
        state = dict(vars(config))

        connection = appium_connection.AppiumConnection(client_config=config)

        self.assertEqual(vars(config), state)
        self.assertIsNot(connection.client_config, config)
        self.assertIs(type(connection.client_config), AppiumClientConfig)
        self.assertEqual(vars(connection.client_config), {**state, '_remote_server_addr': 'https://127.0.0.1:4723'})
        self.assertIs(connection._get_connection_manager().connection_pool_kw['ssl_context'], ssl_context)
        self.assertEqual(connection._proxy_url, 'http://proxy:8080')

    def test_client_config_without_trailing_slash_is_used_as_is(self):
        config = ClientConfig(remote_server_addr='http://127.0.0.1:4723')

        self.assertIs(appium_connection.AppiumConnection(client_config=config).client_config, config)
