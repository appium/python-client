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
import functools
import inspect
import uuid
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from selenium.webdriver.remote.client_config import ClientConfig
from selenium.webdriver.remote.remote_connection import RemoteConnection

from appium.common.helper import library_version, strip_trailing_slash

if TYPE_CHECKING:
    from urllib.parse import ParseResult


PREFIX_HEADER = 'appium/'

HEADER_IDEMOTENCY_KEY = 'X-Idempotency-Key'


# A forwarding mixin or a later wrapper around __init__ may expose only *args and **kwargs.
_CONNECTION_SIGNATURE = inspect.signature(RemoteConnection)


def _bind_connection_args(*args: Any, **kwargs: Any) -> tuple[tuple[Any, ...], dict[str, Any]]:
    """Bind Selenium options and normalize the endpoint without mutating the caller's config."""
    try:
        bound = _CONNECTION_SIGNATURE.bind(*args, **kwargs)
    except TypeError as exc:
        raise TypeError(f'AppiumConnection.__init__() {exc}') from None

    parameters = bound.signature.parameters
    # A wrapper can expose the URL but still hide client_config inside **kwargs.
    if not {'remote_server_addr', 'client_config'}.issubset(parameters) and any(
        p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD) for p in parameters.values()
    ):
        return _normalize_wrapped_args(args, kwargs)

    _normalize_options(bound.arguments)
    # Preserve keyword forwarding for mixins when Selenium accepts named arguments.
    if all(p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY) for p in parameters.values()):
        bound.apply_defaults()
        return (), bound.arguments
    return bound.args, bound.kwargs


def _normalize_wrapped_args(args: tuple[Any, ...], kwargs: dict[str, Any]) -> tuple[tuple[Any, ...], dict[str, Any]]:
    """Handle instrumentation that hid Selenium's signature before Appium was imported."""
    if args and 'remote_server_addr' in kwargs:
        raise TypeError("AppiumConnection.__init__() got multiple values for argument 'remote_server_addr'")
    if len(args) > 1 and 'keep_alive' in kwargs:
        raise TypeError("AppiumConnection.__init__() got multiple values for argument 'keep_alive'")

    _normalize_options(kwargs)
    if not args:
        return (), kwargs

    url, *rest = args
    address = strip_trailing_slash(url) if url else url
    # Preserve keyword forwarding for the legacy (url, keep_alive) form.
    if len(rest) <= 1:
        kwargs['remote_server_addr'] = address
        if rest:
            kwargs['keep_alive'] = rest[0]
        return (), kwargs

    # Selenium knows the order of any further positional options.
    values = [_normalize_config(arg) if isinstance(arg, ClientConfig) else arg for arg in rest]
    return (address, *values), kwargs


def _normalize_options(options: dict[str, Any]) -> None:
    if address := options.get('remote_server_addr'):
        options['remote_server_addr'] = strip_trailing_slash(address)
    if config := options.get('client_config'):
        options['client_config'] = _normalize_config(config)


def _normalize_config(config: ClientConfig) -> ClientConfig:
    address = strip_trailing_slash(config.remote_server_addr)
    if address == config.remote_server_addr:
        return config

    normalized = copy.copy(config)
    normalized.remote_server_addr = address
    return normalized


def _get_new_headers(key: str, headers: dict[str, str]) -> dict[str, str]:
    """Return a new dictionary of heafers without the given key.
    The key match is case-insensitive."""
    lower_key = key.lower()
    return {k: v for k, v in headers.items() if k.lower() != lower_key}


class _classorinstancemethod:
    """Bind the wrapped function to the instance when accessed on one, else to the class.

    Selenium's RemoteConnection.get_remote_connection_headers is bound this way, so that
    a connection uses the user agent and the extra headers of its own client config.
    """

    def __init__(self, func: Callable) -> None:
        self.func = func
        functools.update_wrapper(self, func)  # type: ignore[arg-type]

    def __get__(self, obj: Any, cls: type | None = None) -> Callable:
        return functools.partial(self.func, obj if obj is not None else cls)


class AppiumConnection(RemoteConnection):
    """
    A subclass of selenium.webdriver.remote.remote_connection.Remoteconnection.

    The changes are

    * The default user agent
    * Adds 'X-Idempotency-Key' header in a new session request to avoid proceeding
        the same request multiple times in the Appium server side.
        * https://github.com/appium/appium-base-driver/pull/400
    * Drops the trailing slash of the server address

    If the server address of ``client_config`` ends with a slash, the connection keeps a copy.
    Later changes to the original, like a new ``token``, do not reach the connection then.
    Change ``driver.command_executor.client_config`` instead.
    """

    user_agent = f'{PREFIX_HEADER}{library_version()} ({RemoteConnection.user_agent})'
    extra_headers = {}

    # Type checkers inherit Selenium's constructor. Expose the same signature at runtime.
    if not TYPE_CHECKING:

        @functools.wraps(RemoteConnection.__init__, assigned=('__annotations__',))
        def __init__(self, *args, **kwargs) -> None:
            args, kwargs = _bind_connection_args(*args, **kwargs)
            super().__init__(*args, **kwargs)
            # Detach from Selenium's shared module-level remote_commands dict once at
            # construction time so concurrent WebDriver instances sharing this connection
            # do not race when registering per-driver extension commands.
            if isinstance(getattr(self, '_commands', None), dict):
                self._commands = dict(self._commands)
            self._appium_commands_detached = True

    @_classorinstancemethod
    def get_remote_connection_headers(cls, parsed_url: 'ParseResult', keep_alive: bool = True) -> dict[str, Any]:
        """Override get_remote_connection_headers in RemoteConnection to control the extra headers.
        This method will be used in sending a request method in this class.

        When called on a connection instance, the user agent and the extra headers come from
        that connection's client config, as in RemoteConnection.
        """
        headers = _get_new_headers(
            HEADER_IDEMOTENCY_KEY, super().get_remote_connection_headers(parsed_url, keep_alive=keep_alive)
        )
        if parsed_url.path.endswith('/session'):
            # https://github.com/appium/appium-base-driver/pull/400
            # Keep the per-request idempotency key local: sessions may be created concurrently.
            headers[HEADER_IDEMOTENCY_KEY] = str(uuid.uuid4())
        return headers
