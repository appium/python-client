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

import shutil
import socket
import ssl
import subprocess
import threading
import warnings
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import Mock

import pytest

from appium.webdriver import appium_service
from appium.webdriver.appium_service import AppiumService, is_service_listening


@pytest.fixture(scope='module')
def certificate(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    """Self-signed certificate that is not issued for the address of the server."""
    openssl = shutil.which('openssl')
    if openssl is None:
        pytest.skip('openssl is required to generate a certificate')
    directory = tmp_path_factory.mktemp('certificate')
    cert_path, key_path = directory / 'cert.pem', directory / 'key.pem'
    subprocess.run(
        [openssl, 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1', '-subj', '/CN=localhost']
        + ['-keyout', str(key_path), '-out', str(cert_path)],
        check=True,
        capture_output=True,
    )
    return cert_path, key_path


class StatusServer(ThreadingHTTPServer):
    status = 200
    location: str | None = None

    def __init__(self) -> None:
        super().__init__(('127.0.0.1', 0), StatusHandler)
        self.paths: list[str] = []
        self.filters_during_request: list[list] = []

    @property
    def url(self) -> str:
        return f'https://127.0.0.1:{self.server_port}/status'


class StatusHandler(BaseHTTPRequestHandler):
    server: StatusServer

    def do_GET(self) -> None:
        self.server.paths.append(self.path)
        # The filters another thread of the same process sees while the request is in progress
        self.server.filters_during_request.append(list(warnings.filters))
        is_redirected = self.path == '/ready'
        self.send_response(200 if is_redirected else self.server.status)
        if self.server.location is not None and not is_redirected:
            self.send_header('Location', self.server.location)
        self.send_header('Content-Length', '0')
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        return


@pytest.fixture
def server(certificate: tuple[Path, Path]) -> Iterator[StatusServer]:
    server = StatusServer()
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(*certificate)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    thread = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': 0.01}, daemon=True)
    thread.start()
    yield server
    server.shutdown()
    server.server_close()
    thread.join(timeout=2.0)


class TestServiceListeningOverHttps:
    def test_service_with_self_signed_certificate_is_listening(self, monkeypatch, certificate, server):
        process = Mock()
        process.poll.return_value = None
        monkeypatch.setattr(appium_service.sp, 'Popen', Mock(return_value=process))
        cert_path, key_path = certificate
        args = ['--port', str(server.server_port), '--ssl-cert-path', str(cert_path), '--ssl-key-path', str(key_path)]
        service = AppiumService()

        service.start(node='node', npm='npm', main_script='appium.js', args=args, timeout_ms=5000)

        assert service.is_listening is True
        assert server.paths == ['/status', '/status']

    def test_certificate_is_verified_by_default(self, server):
        assert is_service_listening(server.url, timeout=0.5) is False
        assert server.paths == []
        assert is_service_listening(server.url, timeout=5, verify_certificate=False) is True

    def test_unverified_probe_does_not_touch_warnings(self, server):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            filters = list(warnings.filters)
            assert is_service_listening(server.url, timeout=5, verify_certificate=False) is True

        assert caught == []
        assert server.filters_during_request == [filters]

    @pytest.mark.parametrize('status', [300, 302, 304])
    def test_unverified_probe_accepts_terminal_redirect_status(self, server, status):
        server.status = status

        assert is_service_listening(server.url, timeout=5, verify_certificate=False) is True
        assert server.paths == ['/status']

    @pytest.mark.parametrize('status', [301, 302, 303, 307, 308])
    def test_unverified_probe_follows_redirect(self, server, status):
        server.status = status
        server.location = '/ready'

        assert is_service_listening(server.url, timeout=5, verify_certificate=False) is True
        assert server.paths == ['/status', '/ready']

    @pytest.mark.parametrize(('status', 'location'), [(302, '/status'), (308, '/status'), (404, None), (503, None)])
    def test_unverified_probe_rejects_redirect_loop_and_error_status(self, server, status, location):
        server.status = status
        server.location = location

        assert is_service_listening(server.url, timeout=0.5, verify_certificate=False) is False
        assert server.paths

    @pytest.mark.parametrize('host', ['127.0.0.1', 'invalid..host'])
    def test_unverified_probe_handles_connection_errors(self, host):
        with socket.socket() as unused:
            # Bound but not listening, so that nothing else can answer on this port
            unused.bind(('127.0.0.1', 0))
            url = f'https://{host}:{unused.getsockname()[1]}/status'
            assert is_service_listening(url, timeout=0.5, verify_certificate=False) is False

    def test_http_probe_verifies_certificate_after_redirect_to_https(self, server):
        class RedirectHandler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                self.send_response(302)
                self.send_header('Location', server.url)
                self.send_header('Content-Length', '0')
                self.end_headers()

            def log_message(self, format: str, *args: object) -> None:
                return

        http_server = ThreadingHTTPServer(('127.0.0.1', 0), RedirectHandler)
        thread = threading.Thread(target=http_server.serve_forever, kwargs={'poll_interval': 0.01}, daemon=True)
        thread.start()
        try:
            url = f'http://127.0.0.1:{http_server.server_port}/status'
            assert is_service_listening(url, timeout=0.5) is False
            assert is_service_listening(url, timeout=0.5, verify_certificate=False) is False
            assert server.paths == []
        finally:
            http_server.shutdown()
            http_server.server_close()
            thread.join(timeout=2.0)

    def test_unverified_probe_does_not_follow_redirect_to_other_schemes(self, server):
        with socket.create_server(('127.0.0.1', 0)) as ftp_server:
            ftp_server.settimeout(0.1)
            server.status = 302
            server.location = f'ftp://127.0.0.1:{ftp_server.getsockname()[1]}/x'

            assert is_service_listening(server.url, timeout=0.5, verify_certificate=False) is False
            with pytest.raises(TimeoutError):
                ftp_server.accept()

    def test_unverified_probe_ignores_userinfo(self, server):
        url = server.url.replace('https://', 'https://user:pass@')

        assert is_service_listening(url, timeout=5, verify_certificate=False) is True
        assert server.paths == ['/status']

    def test_unverified_probe_keeps_numeric_ipv6_zone_id(self, monkeypatch):
        getaddrinfo = Mock(side_effect=OSError)
        monkeypatch.setattr(socket, 'getaddrinfo', getaddrinfo)

        assert is_service_listening('https://[fe80::1%12]:4723/status', timeout=0.1, verify_certificate=False) is False
        assert getaddrinfo.call_args.args[0] == 'fe80::1%12'
