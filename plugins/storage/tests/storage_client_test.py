import hashlib
import json
from pathlib import Path

import httpretty
import pytest
import websocket
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.remote.client_config import ClientConfig

from appium.plugins.storage import StorageClient, StorageItem
from appium_testkit.constants import SERVER_URL_BASE
from appium_testkit.mock_server import generic_w3c_driver, get_httpretty_request_body

PREFIX = '/appium/storage'
UPLOAD = {
    'value': {
        'ws': {'stream': '/appium/storage/add/abc/stream', 'events': '/appium/storage/add/abc/events'},
        'ttlMs': 5000,
    }
}


class FakeSocket:
    def __init__(self, url: str, **kwargs):
        self.url = url
        self.kwargs = kwargs
        self.sent: list[bytes] = []
        self.closed = False
        self.incoming: list[str | Exception] = []

    def send_binary(self, data: bytes) -> None:
        self.sent.append(data)

    def recv(self):
        message = self.incoming.pop(0)
        if isinstance(message, Exception):
            raise message
        return message

    def close(self) -> None:
        self.closed = True


@pytest.fixture
def sockets(monkeypatch):
    """Fake web sockets keyed by the last path segment; `events` answers with the configured messages."""
    created: dict[str, FakeSocket] = {}
    events_reply: list[str | Exception] = [json.dumps({'value': {'success': True, 'name': 'a.txt', 'sha1': 'x'}})]

    def create_connection(url, **kwargs):
        sock = FakeSocket(url, **kwargs)
        if url.endswith('/events'):
            sock.incoming = list(events_reply)
        created[url.rsplit('/', 1)[-1]] = sock
        return sock

    monkeypatch.setattr(websocket, 'create_connection', create_connection)
    created['_events_reply'] = events_reply  # type: ignore[assignment]
    return created


def _register(method, path, value, status=200, base=SERVER_URL_BASE):
    httpretty.register_uri(
        method, f'{base}{path}', body=json.dumps({'value': value}), status=status, content_type='application/json'
    )


class TestStorageClientHttp:
    @httpretty.activate
    def test_list(self):
        _register(httpretty.GET, f'{PREFIX}/list', [{'name': 'a.apk', 'path': '/s/a.apk', 'size': 12}])

        assert StorageClient(SERVER_URL_BASE).list() == [StorageItem('a.apk', '/s/a.apk', 12)]

    @httpretty.activate
    def test_delete_and_reset(self):
        _register(httpretty.POST, f'{PREFIX}/delete', True)
        _register(httpretty.POST, f'{PREFIX}/reset', None)
        client = StorageClient(SERVER_URL_BASE)

        assert client.delete('a.apk') is True
        assert get_httpretty_request_body(httpretty.last_request()) == {'name': 'a.apk'}
        client.reset()
        assert httpretty.last_request().path == f'{PREFIX}/reset'

    @httpretty.activate
    def test_close_releases_the_connection_also_as_a_context_manager(self, monkeypatch):
        closed = []
        client = StorageClient(SERVER_URL_BASE)
        monkeypatch.setattr(client._connection, 'close', lambda: closed.append('close'))

        client.close()
        with client:
            pass

        assert closed == ['close', 'close']

    @httpretty.activate
    def test_server_error_is_raised(self):
        httpretty.register_uri(
            httpretty.POST,
            f'{SERVER_URL_BASE}{PREFIX}/delete',
            body=json.dumps({'value': {'error': 'unknown error', 'message': 'storage is broken', 'stacktrace': ''}}),
            status=500,
            content_type='application/json',
        )

        with pytest.raises(WebDriverException, match='storage is broken'):
            StorageClient(SERVER_URL_BASE).delete('a.apk')

    @httpretty.activate
    def test_base_path_is_used_first_then_the_server_root(self):
        base = f'{SERVER_URL_BASE}/wd/hub'
        _register(httpretty.GET, f'{PREFIX}/list', [], base=SERVER_URL_BASE)
        httpretty.register_uri(httpretty.GET, f'{base}{PREFIX}/list', body='Not Found', status=404)

        assert StorageClient(base).list() == []
        assert [r.path for r in httpretty.latest_requests()] == [f'/wd/hub{PREFIX}/list', f'{PREFIX}/list']

    @httpretty.activate
    def test_legacy_prefix_is_the_last_resort(self):
        httpretty.register_uri(httpretty.GET, f'{SERVER_URL_BASE}{PREFIX}/list', body='Not Found', status=404)
        _register(httpretty.GET, '/storage/list', [])

        assert StorageClient(SERVER_URL_BASE).list() == []

    @httpretty.activate
    def test_working_route_is_remembered(self):
        httpretty.register_uri(httpretty.GET, f'{SERVER_URL_BASE}{PREFIX}/list', body='Not Found', status=404)
        _register(httpretty.GET, '/storage/list', [])
        client = StorageClient(SERVER_URL_BASE)
        client.list()
        httpretty.reset()
        httpretty.enable()
        _register(httpretty.GET, '/storage/list', [])

        client.list()
        assert [r.path for r in httpretty.latest_requests()] == ['/storage/list']

    @httpretty.activate
    def test_client_config_authentication_is_used(self):
        _register(httpretty.GET, f'{PREFIX}/list', [])
        config = ClientConfig(SERVER_URL_BASE, username='u', password='p')

        StorageClient(config).list()
        assert httpretty.last_request().headers['Authorization'].startswith('Basic ')

    @httpretty.activate
    def test_from_driver_uses_the_driver_server(self):
        driver = generic_w3c_driver()
        _register(httpretty.GET, f'{PREFIX}/list', [])

        assert StorageClient.from_driver(driver).list() == []


class TestStorageClientAdd:
    @httpretty.activate
    def test_add_uploads_the_file(self, tmp_path: Path, sockets):
        source = tmp_path / 'a.txt'
        source.write_bytes(b'hello' * 30000)  # more than one chunk
        _register(httpretty.POST, f'{PREFIX}/add', UPLOAD['value'])
        _register(httpretty.GET, f'{PREFIX}/list', [])

        StorageClient(SERVER_URL_BASE).add(source)

        request = get_httpretty_request_body(httpretty.last_request())
        paths = [r.path for r in httpretty.latest_requests()]
        assert paths[0] == f'{PREFIX}/list'
        assert paths[-1] == f'{PREFIX}/add'
        assert request == {'name': 'a.txt', 'sha1': hashlib.sha1(source.read_bytes()).hexdigest()}
        stream, events = sockets['stream'], sockets['events']
        assert stream.url == SERVER_URL_BASE.replace('http', 'ws') + '/appium/storage/add/abc/stream'
        assert events.url == SERVER_URL_BASE.replace('http', 'ws') + '/appium/storage/add/abc/events'
        assert b''.join(stream.sent) == source.read_bytes()
        assert len(stream.sent) == 3
        assert stream.closed and events.closed
        assert stream.kwargs['suppress_origin'] is True

    @httpretty.activate
    def test_add_with_a_remote_name(self, tmp_path: Path, sockets):
        source = tmp_path / 'local.bin'
        source.write_bytes(b'x')
        _register(httpretty.POST, f'{PREFIX}/add', UPLOAD['value'])
        _register(httpretty.GET, f'{PREFIX}/list', [])

        StorageClient(SERVER_URL_BASE).add(str(source), name='remote.bin')

        assert get_httpretty_request_body(httpretty.last_request())['name'] == 'remote.bin'

    @httpretty.activate
    def test_upload_failure_is_raised(self, tmp_path: Path, sockets):
        source = tmp_path / 'a.txt'
        source.write_bytes(b'x')
        _register(httpretty.POST, f'{PREFIX}/add', UPLOAD['value'])
        _register(httpretty.GET, f'{PREFIX}/list', [])
        sockets['_events_reply'][:] = [  # type: ignore[index]
            json.dumps({'value': {'error': 'invalid argument', 'message': 'sha1 mismatch'}})
        ]

        with pytest.raises(WebDriverException, match='sha1 mismatch.*invalid argument'):
            StorageClient(SERVER_URL_BASE).add(source)
        assert sockets['events'].closed

    @httpretty.activate
    def test_missing_confirmation_times_out(self, tmp_path: Path, sockets):
        source = tmp_path / 'a.txt'
        source.write_bytes(b'x')
        _register(httpretty.POST, f'{PREFIX}/add', UPLOAD['value'])
        _register(httpretty.GET, f'{PREFIX}/list', [])
        sockets['_events_reply'][:] = [websocket.WebSocketTimeoutException()]  # type: ignore[index]

        with pytest.raises(WebDriverException, match='within 5000ms'):
            StorageClient(SERVER_URL_BASE).add(source)

    @httpretty.activate
    def test_secure_server_uses_wss_and_auth_headers(self, tmp_path: Path, sockets):
        source = tmp_path / 'a.txt'
        source.write_bytes(b'x')
        base = 'https://appium.example.com:443'
        _register(httpretty.POST, f'{PREFIX}/add', UPLOAD['value'], base=base)
        _register(httpretty.GET, f'{PREFIX}/list', [], base=base)
        config = ClientConfig(base, username='u', password='p')

        StorageClient(config).add(source)

        assert sockets['events'].url.startswith('wss://appium.example.com')
        assert any(h.startswith('Authorization: Basic ') for h in sockets['events'].kwargs['header'])
