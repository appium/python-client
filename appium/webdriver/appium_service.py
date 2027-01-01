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

import os
import re
import shutil
import subprocess as sp
import sys
import time
from collections.abc import Callable, Mapping
from ipaddress import IPv6Address, ip_address
from typing import Any

from selenium.webdriver.remote.remote_connection import urllib3

from appium.common.logger import logger

DEFAULT_HOST = '127.0.0.1'
DEFAULT_PORT = 4723
STARTUP_TIMEOUT_MS = 60000
STOP_TIMEOUT_SEC = 5.5
STATE_CHECK_INTERVAL_MS = 500
MAIN_SCRIPT_PATH = 'appium/build/lib/main.js'
STATUS_URL = '/status'
DEFAULT_BASE_PATH = '/'
HTTP_STATUS_ERROR = 400


class AppiumServiceError(RuntimeError):
    pass


class AppiumStartupError(RuntimeError):
    pass


class AppiumService:
    def __init__(self) -> None:
        self._process: sp.Popen | None = None
        self._cmd: list[str] | None = None

    def start(self, **kwargs: Any) -> sp.Popen:
        """Starts Appium service with given arguments.

        If you use the service to start Appium 1.x
        then consider providing ['--base-path', '/wd/hub'] arguments. By default,
        the service assumes Appium server listens on '/' path, which is the default path
        for Appium 2.

        The service will be forcefully restarted if it is already running.

        Args:
            env (dict): Environment variables mapping passed to the Appium server process.
                The current process environment is inherited by default. Also affects
                discovery when `node`, `npm`, or `main_script` are not provided explicitly:
                `node`/`npm` are searched on `env['PATH']` first before falling back to the
                parent `PATH`, and lookup subprocesses run with `env` merged over the parent
                environment (keeping the parent's `NODE_OPTIONS`).
            node (str): The full path to the main NodeJS executable. The service will try
                to retrieve it automatically if not provided.
            npm (str): The full path to the Node Package Manager (npm) script. Used only
                when `main_script` is not provided to locate Appium via `npm root`;
                retrieved automatically from PATH if available. Without `npm`, automatic
                resolution only finds Appium if Node can resolve it (for example via
                `NODE_PATH` or a local `node_modules` directory) rather than a global npm
                install, so pass `main_script` explicitly or set `NODE_PATH`.
            stdout (int): Check the documentation for subprocess.Popen for more details.
                The default value is subprocess.DEVNULL on Windows and subprocess.PIPE on other platforms.
            stderr (int): Check the documentation for subprocess.Popen for more details.
                The default value is subprocess.DEVNULL on Windows and subprocess.PIPE on other platforms.
            timeout_ms (int): The maximum time to wait until Appium process starts listening
                for HTTP connections. A successful status response received at or after the deadline
                counts as a timeout. A zero or negative value skips the check.
                60000 ms by default.
            main_script (str): The full path to the main Appium executable
                (usually located at build/lib/main.js). If not set
                then the service tries to detect the path automatically via `npm` or Node
                module resolution (`NODE_PATH` / local `node_modules`).
            args (str): List of Appium arguments (all must be strings). Check
                https://appium.io/docs/en/writing-running-appium/server-args/ for more details
                about possible arguments and their values.

        Returns: You can use Popen.communicate interface or stderr/stdout properties
            of the instance (stdout/stderr must not be set to None in such case) in order to retrieve the actual process
            output.

        """
        self.stop()

        env = kwargs.get('env')
        node: str = kwargs.get('node') or get_node(env=env)
        npm: str | None = kwargs.get('npm')
        main_script: str = kwargs.get('main_script') or get_main_script(node, npm, env=env)
        # A workaround for https://github.com/appium/python-client/issues/534
        default_std = sp.DEVNULL if sys.platform == 'win32' else sp.PIPE
        stdout = kwargs.get('stdout', default_std)
        stderr = kwargs.get('stderr', default_std)
        timeout_ms = int(kwargs['timeout_ms']) if 'timeout_ms' in kwargs else STARTUP_TIMEOUT_MS
        args: list[str] = [node, main_script]
        if 'args' in kwargs:
            args.extend(kwargs['args'])
        server_url = _make_server_url(args) if timeout_ms > 0 else None
        self._cmd = args
        self._process = sp.Popen(args=args, stdout=stdout, stderr=stderr, env=env)
        error_msg: str | None = None
        npm_arg = f", 'npm' ({npm})" if npm else ''
        startup_failure_msg = (
            'Appium server process is unable to start. Make sure proper values have been '
            f"provided to 'node' ({node}){npm_arg} and 'main_script' ({main_script}) "
            f'method arguments.'
        )
        if server_url is not None:
            try:
                if not is_service_listening(
                    server_url,
                    timeout=timeout_ms / 1000,
                    custom_validator=self._assert_is_running,
                    verify_certificate=False,
                ):
                    error_msg = (
                        f'Appium server has started but is not listening on {server_url} '
                        f'within {timeout_ms}ms timeout. Make sure proper values have been provided '
                        f'to --base-path, --address and --port process arguments.'
                    )
            except AppiumStartupError:
                error_msg = startup_failure_msg
            except BaseException:
                try:
                    self.stop()
                except BaseException:
                    logger.warning('Failed to stop Appium after a startup error', exc_info=True)
                raise
        elif not self.is_running:
            error_msg = startup_failure_msg
        if error_msg is not None:
            if stderr == sp.PIPE and self._process.stderr is not None:
                # The server might still be running, for example if it does not listen on the expected URL.
                # Reading its stderr before the process exits would block forever, so terminate it first.
                err_output = self._terminate_process(STOP_TIMEOUT_SEC)
                if err_output:
                    error_msg += f'\nOriginal error: {str(err_output)}'
            self.stop()
            raise AppiumServiceError(error_msg)
        return self._process

    def stop(self, timeout: float = STOP_TIMEOUT_SEC) -> bool:
        """Stops Appium service if it is running.

        The call will be ignored if the service is not running
        or has been already stopped.

        Args:
            timeout: The maximum time in float seconds to wait for the server process to terminate

        Returns:
            `True` if the service was running before being stopped
        """
        was_running = self.is_running
        if was_running:
            self._terminate_process(timeout)
        else:
            self._process = None
            self._cmd = None
        return was_running

    def _terminate_process(self, timeout: float) -> bytes | str | None:
        """Terminate the process and collect stderr within bounded waits."""
        process = self._process
        if process is None:
            return None
        try:
            process.terminate()
            try:
                _, stderr = process.communicate(timeout=timeout)
            except sp.SubprocessError:
                if sys.platform == 'win32':
                    sp.call(['taskkill', '/f', '/pid', str(process.pid)])
                else:
                    process.kill()
                try:
                    _, stderr = process.communicate(timeout=timeout)
                except sp.TimeoutExpired as e:
                    # Another process might still hold stderr open. Keep the output read so far.
                    stderr = e.stderr
            return stderr
        except BaseException:
            process.kill()
            try:
                process.wait(timeout=timeout)
            except sp.TimeoutExpired:
                logger.warning('Appium did not exit within %s seconds after kill', timeout)
            raise
        finally:
            self._process = None
            self._cmd = None

    @property
    def is_running(self) -> bool:
        """Check if the service is running.

        :return: `True` if the service is running
        """
        return self._process is not None and self._cmd is not None and self._process.poll() is None

    @property
    def is_listening(self) -> bool:
        """Check if the service is listening on the given/default host/port.

        The fact, that the service is running, does not always mean it is listening.
        The default host/port/base path values can be customized by providing
        --address/--port/--base-path command line arguments while starting the service.

        Returns:
            `True` if the service is running and listening on the given/default host/port
        """
        if not self.is_running:
            return False

        assert self._cmd
        try:
            return is_service_listening(
                _make_server_url(self._cmd),
                timeout=STATE_CHECK_INTERVAL_MS / 100.0,  # 5 seconds
                custom_validator=self._assert_is_running,
                verify_certificate=False,
            )
        except AppiumStartupError:
            return False

    def _assert_is_running(self) -> None:
        if not self.is_running:
            raise AppiumStartupError()


def is_service_listening(
    url: str,
    timeout: float = 5,
    custom_validator: Callable[[], None] | None = None,
    *,
    verify_certificate: bool = True,
) -> bool:
    """
    Check if the service is running

    Args:
        url: Full server url
        timeout: Timeout in float seconds
        custom_validator: Custom callable method to be executed upon each validation loop before the timeout happens
        verify_certificate: Whether to verify the server certificate for HTTPS urls. Set it to False to detect
            a local server that uses a self-signed certificate. Certificate verification is skipped only
            when the initial url is HTTPS.

    Returns:
        True only if a successful status response is received before the deadline.
        A response received at or after the deadline returns False, even if the request started earlier.
    """
    deadline = time.perf_counter() + timeout
    # The polling loop handles retries. Keep redirect handling, but don't let
    # connection retries or Retry-After sleeps consume the startup timeout.
    retries = urllib3.Retry.DEFAULT.new(connect=0, read=0, other=0, respect_retry_after_header=False)
    # An HTTP probe keeps certificate verification, including when it redirects to HTTPS.
    skip_verification = not verify_certificate and url.lower().startswith('https://')
    conn = _make_unverified_pool_manager(retries) if skip_verification else urllib3.PoolManager(retries=retries)
    while time.perf_counter() < deadline:
        if custom_validator is not None:
            custom_validator()
        remaining = deadline - time.perf_counter()
        if remaining <= 0:
            break
        request_timeout = min(1.0, remaining)
        try:
            resp = conn.request('GET', url, timeout=urllib3.Timeout(total=request_timeout))
            if resp.status < HTTP_STATUS_ERROR:
                return time.perf_counter() < deadline
        except urllib3.exceptions.HTTPError:
            pass
        remaining = deadline - time.perf_counter()
        if remaining <= 0:
            break
        time.sleep(min(STATE_CHECK_INTERVAL_MS / 1000.0, remaining))
    return False


def get_node(env: Mapping[str, str] | None = None) -> str:
    """Return the full path to the Node.js executable.

    Args:
        env: Optional environment mapping whose `PATH` (matched case-insensitively
            on Windows) is searched before falling back to the current process `PATH`.

    Returns:
        Full path to the `node` executable.

    Raises:
        AppiumServiceError: If `node` cannot be found.
    """
    result = _which_in_env('node', env)
    if result is None:
        raise AppiumServiceError('NodeJS main executable cannot be found. Make sure it is installed and present in PATH')
    return result


def get_npm(env: Mapping[str, str] | None = None) -> str:
    """Return the full path to the npm executable.

    Args:
        env: Optional environment mapping whose `PATH` (matched case-insensitively
            on Windows) is searched before falling back to the current process `PATH`.

    Returns:
        Full path to the `npm` executable.

    Raises:
        AppiumServiceError: If `npm` cannot be found.
    """
    result = _which_in_env('npm', env)
    if result is None:
        raise AppiumServiceError(
            'Node Package Manager executable cannot be found. Make sure it is installed and present in PATH'
        )
    return result


def get_main_script(
    node: str | None,
    npm: str | None,
    env: Mapping[str, str] | None = None,
) -> str:
    """Resolve the path to the Appium server main script.

    Searches for `appium/build/lib/main.js` via `npm root -g`, then `npm root`,
    and falls back to Node's `require.resolve`. `npm` is optional: when omitted
    and unavailable in PATH, resolution skips npm and uses Node directly.

    Args:
        node: Full path to the Node.js executable, or `None` to look it up in PATH.
        npm: Full path to the npm executable, or `None` to look it up in PATH if available.
        env: Environment variables mapping merged over the current process environment
            for lookup subprocesses (with the current process `PATH` appended as a
            fallback so `node` and `npm` remain discoverable, while keeping the current
            process `NODE_OPTIONS`), or `None` to inherit the current process environment.

    Returns:
        Full path to the Appium main script.

    Raises:
        AppiumServiceError: If the main script cannot be located.
    """
    result: str | None = None
    npm_path: str | None = npm
    lookup_env = _build_lookup_env(env)
    if not npm_path:
        try:
            npm_path = get_npm(env=env)
        except AppiumServiceError:
            npm_path = None
    if npm_path:
        for args in [['root', '-g'], ['root']]:
            try:
                modules_root = sp.check_output([npm_path] + args, env=lookup_env).strip().decode('utf-8')
                full_path = os.path.join(modules_root, *MAIN_SCRIPT_PATH.split('/'))
                if os.path.exists(full_path):
                    result = full_path
                    break
            except sp.CalledProcessError:
                continue
    if result is None:
        node_path = node or get_node(env=env)
        try:
            result = (
                sp.check_output(
                    [node_path, '-e', f'console.log(require.resolve("{MAIN_SCRIPT_PATH}"))'],
                    stderr=sp.PIPE,
                    env=lookup_env,
                )
                .decode('utf-8')
                .strip()
            )
        except sp.CalledProcessError as e:
            details = _extract_node_error(e.stderr or e.output)
            if npm_path is None:
                msg = (
                    f'Cannot locate Appium main script ({MAIN_SCRIPT_PATH}): npm executable was not found in PATH '
                    f'and Node could not resolve it. Provide main_script or ensure Appium is resolvable via NODE_PATH.'
                )
            else:
                msg = (
                    f'Cannot locate Appium main script ({MAIN_SCRIPT_PATH}): not found via npm ({npm_path}) '
                    f'and Node could not resolve it. Provide main_script or ensure Appium is installed.'
                )
            if details:
                msg = f'{msg}\nOriginal error: {details}'
            raise AppiumServiceError(msg) from e
    return result


def _find_env_key(env: Mapping[str, str], target_key: str) -> str | None:
    if sys.platform == 'win32':
        target_upper = target_key.upper()
        matched: str | None = None
        for key in env:
            if key.upper() == target_upper:
                matched = key
        return matched
    return target_key if target_key in env else None


def _get_env_path(env: Mapping[str, str] | None) -> str | None:
    if env is None:
        return None
    key = _find_env_key(env, 'PATH')
    return env[key] if key is not None else None


def _build_lookup_env(env: Mapping[str, str] | None) -> dict[str, str] | None:
    if env is None:
        return None
    parent_path = _get_env_path(os.environ)
    env_path = _get_env_path(env)
    if sys.platform == 'win32':
        merged: dict[str, str] = {}
        upper_to_key: dict[str, str] = {}
        for source in (os.environ, env):
            for key, value in source.items():
                upper = key.upper()
                existing_key = upper_to_key.get(upper)
                if existing_key is not None and existing_key != key:
                    del merged[existing_key]
                merged[key] = value
                upper_to_key[upper] = key
    else:
        merged = {**os.environ, **env}
    if parent_path:
        path_key = _find_env_key(merged, 'PATH') or 'PATH'
        if not env_path:
            merged[path_key] = parent_path
        elif env_path != parent_path:
            merged[path_key] = f'{env_path}{os.pathsep}{parent_path}'
    parent_node_options_key = _find_env_key(os.environ, 'NODE_OPTIONS')
    merged_node_options_key = _find_env_key(merged, 'NODE_OPTIONS')
    if merged_node_options_key is not None and merged_node_options_key != parent_node_options_key:
        del merged[merged_node_options_key]
    if parent_node_options_key is not None:
        merged[parent_node_options_key] = os.environ[parent_node_options_key]
    return merged


def _which_in_env(cmd: str, env: Mapping[str, str] | None) -> str | None:
    env_path = _get_env_path(env)
    if env_path:
        found = shutil.which(cmd, path=env_path)
        if found is not None:
            return found
    return shutil.which(cmd)


def _extract_node_error(raw_output: bytes | str | None) -> str:
    if not raw_output:
        return ''
    text = raw_output.decode('utf-8', errors='replace') if isinstance(raw_output, bytes) else str(raw_output)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return next((line for line in lines if re.match(r'^[A-Za-z]*Error(?: \[\w+\])?:', line)), lines[0] if lines else '')


class _UnverifiedHTTPSConnection(urllib3.connection.HTTPSConnection):
    """HTTPS connection that skips the certificate verification without a warning.

    urllib3 emits InsecureRequestWarning unless the connection is marked as verified, and
    hiding the warning would change the warning filters of the whole process.
    """

    def connect(self) -> None:
        super().connect()
        self.is_verified = True


class _UnverifiedHTTPSConnectionPool(urllib3.HTTPSConnectionPool):
    ConnectionCls = _UnverifiedHTTPSConnection


def _make_unverified_pool_manager(retries: urllib3.Retry) -> urllib3.PoolManager:
    manager = urllib3.PoolManager(retries=retries, cert_reqs='CERT_NONE')
    manager.pool_classes_by_scheme = {**manager.pool_classes_by_scheme, 'https': _UnverifiedHTTPSConnectionPool}
    return manager


def _parse_arg_value(args: list[str], arg_names: set[str], default: str) -> str:
    # Match Appium's argparse store action: the last occurrence wins.
    end = args.index('--') if '--' in args else len(args)
    for idx in range(end - 1, -1, -1):
        arg = args[idx]
        if arg in arg_names and idx < end - 1:
            return args[idx + 1]
        name, separator, value = arg.partition('=')
        if separator and name in arg_names:
            return value
        # Accept an optional leading + while keeping the base-path alias -pa distinct.
        if '-p' in arg_names and arg.startswith('-p') and arg[2:].removeprefix('+').isdecimal():
            return arg[2:]
        if '-a' in arg_names and arg.startswith('-a') and arg[2:]:
            return arg[2:]
    return default


def _long_option_prefixes(option: str, shortest: str) -> set[str]:
    # Appium's argparse accepts unambiguous prefixes. Shorter ones can
    # collide with unrelated options such as --plugin or --allow-insecure.
    return {option[:end] for end in range(len(shortest), len(option) + 1)}


_PORT_ARGS = _long_option_prefixes('--port', '--po') | {'-p'}
_BASE_PATH_ARGS = _long_option_prefixes('--base-path', '--ba') | {'-pa'}
_ADDRESS_ARGS = _long_option_prefixes('--address', '--ad') | {'-a'}
_SSL_CERT_ARGS = _long_option_prefixes('--ssl-cert-path', '--ssl-c')
_SSL_KEY_ARGS = _long_option_prefixes('--ssl-key-path', '--ssl-k')


def _parse_port(args: list[str]) -> int:
    return int(_parse_arg_value(args, _PORT_ARGS, str(DEFAULT_PORT)))


def _parse_base_path(args: list[str]) -> str:
    return _parse_arg_value(args, _BASE_PATH_ARGS, DEFAULT_BASE_PATH)


def _parse_host(args: list[str]) -> str:
    return _parse_arg_value(args, _ADDRESS_ARGS, DEFAULT_HOST)


def _parse_protocol(args: list[str]) -> str:
    cert = _parse_arg_value(args, _SSL_CERT_ARGS, '')
    key = _parse_arg_value(args, _SSL_KEY_ARGS, '')
    return 'https' if cert and key else 'http'


def _make_status_path(args: list[str]) -> str:
    base_path = re.sub(r'/+$', '', _parse_base_path(args))
    # The server adds a missing leading slash, so `--base-path wd/hub` serves /wd/hub
    if base_path and not base_path.startswith('/'):
        base_path = f'/{base_path}'
    return f'{base_path}{STATUS_URL}'


def _make_server_url(args: list[str]) -> str:
    host = _parse_host(args)
    try:
        address = ip_address(host)
    except ValueError:
        pass
    else:
        if isinstance(address, IPv6Address) and address.ipv4_mapped is not None and address.ipv4_mapped.is_unspecified:
            # ::ffff:0.0.0.0 is the IPv4 wildcard, so the server listens on IPv4 interfaces only
            address = address.ipv4_mapped
        if address.is_unspecified:
            # A server listening on all interfaces (0.0.0.0 or ::) answers on the loopback address,
            # while Windows refuses a connection to the unspecified address itself
            host = '::1' if isinstance(address, IPv6Address) else '127.0.0.1'
        if isinstance(address, IPv6Address):
            host = f'[{host}]'
    return f'{_parse_protocol(args)}://{host}:{_parse_port(args)}{_make_status_path(args)}'


if __name__ == '__main__':
    service = AppiumService()
    service.start(args=['--address', '127.0.0.1', '-p', str(DEFAULT_PORT)])
    # service.start(args=['--address', '127.0.0.1', '-p', '80'], timeout_ms=2000)
    assert service.is_running
    assert service.is_listening
    service.stop()
    assert not service.is_running
    assert not service.is_listening
