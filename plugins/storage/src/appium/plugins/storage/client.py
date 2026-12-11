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

import copy
import hashlib
import json
import os
import ssl
from collections.abc import Mapping
from http import HTTPStatus
from types import TracebackType
from typing import Any, Protocol
from urllib.parse import urlsplit, urlunsplit

import websocket
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.remote.client_config import ClientConfig
from selenium.webdriver.remote.remote_connection import RemoteConnection
from typing_extensions import Self

from appium.webdriver.appium_connection import AppiumConnection
from appium.webdriver.errorhandler import AppiumErrorHandler

from .item import StorageItem

__all__ = ['StorageClient']

CHUNK_SIZE = 64 * 1024  # the plugin recommends 64 KB chunks

_ADD = 'storageAdd'
_LIST = 'storageList'
_DELETE = 'storageDelete'
_RESET = 'storageReset'
_ENDPOINTS = {_ADD: ('POST', 'add'), _LIST: ('GET', 'list'), _DELETE: ('POST', 'delete'), _RESET: ('POST', 'reset')}


class _HasCommandExecutor(Protocol):
    command_executor: RemoteConnection


class StorageClient:
    """Client of the Appium storage plugin (https://github.com/appium/appium/tree/master/packages/storage-plugin).

    The plugin keeps one storage per server process, shared by all sessions, and its routes work
    without a session. The server must be started with `--use-plugins=storage`.

    Usage:
        | storage = StorageClient('http://127.0.0.1:4723')
        | storage.add('/path/to/app.apk')
        | [item.name for item in storage.list()]
        | storage.delete('app.apk')
    """

    PREFIX = '/appium/storage'
    LEGACY_PREFIX = '/storage'

    def __init__(self, server: str | ClientConfig) -> None:
        """
        Args:
            server: The address of the Appium server including the base path if there is one,
                or a client config (authentication, proxy, certificates, timeouts) whose address is that.
        """
        config = ClientConfig(server) if isinstance(server, str) else copy.copy(server)
        parts = urlsplit(config.remote_server_addr)
        self._base_path = parts.path.rstrip('/')
        self._origin = (parts.scheme, parts.netloc)
        # The routes below carry the whole path, so the connection only needs the origin
        config.remote_server_addr = urlunsplit((parts.scheme, parts.netloc, '', '', ''))
        self._config = config
        self._connection = AppiumConnection(client_config=config)
        self._error_handler = AppiumErrorHandler()
        # Most recent plugin layout first: v3+ mounts under the base path, v2 at the server root,
        # plugin versions before 1.2.0 only under the legacy prefix
        roots = [self._base_path, ''] if self._base_path else ['']
        self._route_roots = [f'{root}{prefix}' for prefix in (self.PREFIX, self.LEGACY_PREFIX) for root in roots]
        self._route_index = 0
        self._storage_ready = False

    @classmethod
    def from_driver(cls, driver: _HasCommandExecutor) -> Self:
        """Create a client that talks to the server of the driver the same way (address, authentication, proxy...).

        The plugin does not need the session, so the client stays usable after the driver is quit.
        """
        return cls(driver.command_executor.client_config)

    def add(self, file: str | os.PathLike[str], name: str | None = None) -> None:
        """Upload a local file to the server storage.

        Args:
            file: Path of the local file.
            name: The name of the file in the storage; the local file name by default.
                An existing storage item with the same name is replaced.

        Raises:
            WebDriverException: The server rejected the upload or did not confirm it in time.
        """
        path = os.fspath(file)
        self._ensure_storage_ready()
        remote_name = name or os.path.basename(path)
        value = self._call(_ADD, {'name': remote_name, 'sha1': _sha1(path)})
        ttl_s = value['ttlMs'] / 1000
        stream_url = self._ws_url(value['ws']['stream'])
        events_url = self._ws_url(value['ws']['events'])
        # The events socket must be open before the upload finishes to receive its result
        events = self._open_socket(events_url, ttl_s)
        try:
            stream = self._open_socket(stream_url, ttl_s)
            try:
                with open(path, 'rb') as source:
                    while chunk := source.read(CHUNK_SIZE):
                        stream.send_binary(chunk)
            finally:
                stream.close()
            self._check_upload_event(events, remote_name, value['ttlMs'])
        finally:
            events.close()

    def _ensure_storage_ready(self) -> None:
        # The server creates its storage lazily. If the first upload does it, the stream socket
        # can receive the file before the server listens to it and the upload never completes.
        if not self._storage_ready:
            self._call(_LIST)
            self._storage_ready = True

    def list(self) -> list[StorageItem]:
        """List the items of the server storage."""
        return [StorageItem(name=i['name'], path=i['path'], size=i['size']) for i in self._call(_LIST)]

    def delete(self, name: str) -> bool:
        """Delete an item from the server storage.

        Returns:
            `True` if the item was deleted.
        """
        return bool(self._call(_DELETE, {'name': name}))

    def reset(self) -> None:
        """Delete all items of the server storage."""
        self._call(_RESET)

    def close(self) -> None:
        """Release the HTTP connections."""
        self._connection.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None) -> None:
        self.close()

    def _call(self, command: str, payload: Mapping[str, Any] | None = None) -> Any:
        method, endpoint = _ENDPOINTS[command]
        response: dict[str, Any] = {}
        for index in range(self._route_index, len(self._route_roots)):
            self._connection.add_command(command, method, f'{self._route_roots[index]}/{endpoint}')
            response = self._connection.execute(command, dict(payload or {}))
            if response.get('status') != HTTPStatus.NOT_FOUND:
                if _is_success(response):
                    self._route_index = index
                break
        self._error_handler.check_response(response)
        return response.get('value')

    def _ws_url(self, path: str) -> str:
        # The paths reported by the plugin are relative to the server root
        scheme, netloc = self._origin
        return urlunsplit(('wss' if scheme == 'https' else 'ws', netloc, path, '', ''))

    def _open_socket(self, url: str, timeout_s: float) -> websocket.WebSocket:
        headers = {**(self._config.extra_headers or {}), **(self._config.get_auth_header() or {})}
        sslopt: dict[str, Any] = {}
        if self._config.ignore_certificates:
            sslopt['cert_reqs'] = ssl.CERT_NONE
        elif self._config.ca_certs:
            sslopt['ca_certs'] = self._config.ca_certs
        # The server rejects upgrades that carry a browser Origin header, which websocket-client adds by default
        return websocket.create_connection(
            url,
            timeout=timeout_s,
            header=[f'{k}: {v}' for k, v in headers.items()],
            sslopt=sslopt,
            suppress_origin=True,
        )

    @staticmethod
    def _check_upload_event(events: websocket.WebSocket, name: str, ttl_ms: int) -> None:
        try:
            message = events.recv()
        except websocket.WebSocketTimeoutException as e:
            raise WebDriverException(
                f"Could not receive a confirmation about adding '{name}' to the server storage within {ttl_ms}ms timeout"
            ) from e
        text = message.decode('utf-8') if isinstance(message, bytes) else message
        try:
            value = json.loads(text)['value']
            if value.get('success') is True:
                return
            error, detail = value.get('error'), str(value.get('message'))
        except (ValueError, KeyError, AttributeError) as e:
            raise WebDriverException(text) from e
        raise WebDriverException(detail if error in (None, 'unknown error') else f'{detail} (error code: "{error}")')


def _is_success(response: Mapping[str, Any]) -> bool:
    # Selenium adds an HTTP `status` only to error responses
    status = response.get('status')
    return status is None or status == 0 or (isinstance(status, int) and HTTPStatus.OK <= status < HTTPStatus.MULTIPLE_CHOICES)


def _sha1(path: str) -> str:
    digest = hashlib.sha1(usedforsecurity=False)
    with open(path, 'rb') as source:
        while chunk := source.read(CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()
