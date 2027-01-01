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

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import ANY, Mock, call

import pytest
from selenium.webdriver.remote.remote_connection import urllib3

from appium.webdriver import appium_service
from appium.webdriver.appium_service import AppiumService, AppiumServiceError, AppiumStartupError, is_service_listening


class TestAppiumService:
    def test_get_instance(self):
        assert AppiumService()

    def test_get_node_found(self, monkeypatch):
        which = Mock(return_value='/usr/bin/node')
        monkeypatch.setattr(appium_service.shutil, 'which', which)
        assert appium_service.get_node() == '/usr/bin/node'
        which.assert_called_once_with('node')

    def test_get_node_not_found(self, monkeypatch):
        which = Mock(return_value=None)
        monkeypatch.setattr(appium_service.shutil, 'which', which)
        with pytest.raises(AppiumServiceError, match='NodeJS main executable cannot be found'):
            appium_service.get_node()
        which.assert_called_once_with('node')

    def test_get_npm_found(self, monkeypatch):
        which = Mock(return_value='/usr/bin/npm')
        monkeypatch.setattr(appium_service.shutil, 'which', which)
        assert appium_service.get_npm() == '/usr/bin/npm'
        which.assert_called_once_with('npm')

    def test_get_npm_not_found(self, monkeypatch):
        which = Mock(return_value=None)
        monkeypatch.setattr(appium_service.shutil, 'which', which)
        with pytest.raises(AppiumServiceError, match='Node Package Manager executable cannot be found'):
            appium_service.get_npm()
        which.assert_called_once_with('npm')

    @pytest.mark.parametrize(
        ('getter', 'cmd'),
        [
            (appium_service.get_node, 'node'),
            (appium_service.get_npm, 'npm'),
        ],
    )
    @pytest.mark.parametrize(
        ('platform', 'env', 'expected_path'),
        [
            ('linux', {'PATH': '/opt/node/bin'}, '/opt/node/bin'),
            ('win32', {'Path': r'C:\node\bin'}, r'C:\node\bin'),
            ('win32', {'PATH': r'C:\parent\bin', 'Path': r'C:\node22'}, r'C:\node22'),
        ],
    )
    def test_get_executable_uses_env_path(self, monkeypatch, getter, cmd, platform, env, expected_path):
        which = Mock(return_value=f'/custom/{cmd}')
        monkeypatch.setattr(appium_service.sys, 'platform', platform)
        monkeypatch.setattr(appium_service.shutil, 'which', which)

        assert getter(env=env) == f'/custom/{cmd}'
        which.assert_called_once_with(cmd, path=expected_path)

    @pytest.mark.parametrize(
        ('getter', 'cmd'),
        [
            (appium_service.get_node, 'node'),
            (appium_service.get_npm, 'npm'),
        ],
    )
    def test_get_executable_falls_back_to_parent_path(self, monkeypatch, getter, cmd):
        which = Mock(side_effect=[None, f'/usr/local/bin/{cmd}'])
        monkeypatch.setattr(appium_service.shutil, 'which', which)

        assert getter(env={'PATH': '/opt/android/platform-tools'}) == f'/usr/local/bin/{cmd}'
        assert which.call_args_list == [
            call(cmd, path='/opt/android/platform-tools'),
            call(cmd),
        ]

    def test_start_with_main_script_does_not_require_npm(self, monkeypatch):
        process = Mock()
        process.poll.return_value = None
        popen = Mock(return_value=process)
        which = Mock(return_value=None)
        monkeypatch.setattr(appium_service.shutil, 'which', which)
        monkeypatch.setattr(appium_service.sp, 'Popen', popen)

        service = AppiumService()
        service.start(node='/usr/bin/node', main_script='/opt/appium/main.js', timeout_ms=0)

        assert service.is_running
        which.assert_not_called()
        assert popen.call_args.kwargs['args'] == ['/usr/bin/node', '/opt/appium/main.js']

    def test_get_main_script_falls_back_to_node_when_npm_missing(self, monkeypatch):
        check_output = Mock(return_value=b'/opt/appium/build/lib/main.js\n')
        which = Mock(return_value=None)
        monkeypatch.setattr(appium_service.shutil, 'which', which)
        monkeypatch.setattr(appium_service.sp, 'check_output', check_output)

        result = appium_service.get_main_script(node='/usr/bin/node', npm=None)

        assert result == '/opt/appium/build/lib/main.js'
        which.assert_called_once_with('npm')
        check_output.assert_called_once_with(
            ['/usr/bin/node', '-e', f'console.log(require.resolve("{appium_service.MAIN_SCRIPT_PATH}"))'],
            stderr=appium_service.sp.PIPE,
            env=None,
        )

    def test_get_main_script_raises_when_npm_missing_and_node_resolve_fails(self, monkeypatch):
        stderr = (
            b'node:internal/modules/cjs/loader:1228\n'
            b'  throw err;\n'
            b'  ^\n\n'
            b"Error: Cannot find module 'appium/build/lib/main.js'\n"
            b'Require stack:\n'
            b'- /secret/workspace/[eval]\n'
            b'    at Function._resolveFilename (node:internal/modules/cjs/loader:1225:15)\n'
        )
        err = appium_service.sp.CalledProcessError(1, ['node'], output=b'', stderr=stderr)
        check_output = Mock(side_effect=err)
        which = Mock(return_value=None)
        monkeypatch.setattr(appium_service.shutil, 'which', which)
        monkeypatch.setattr(appium_service.sp, 'check_output', check_output)

        with pytest.raises(AppiumServiceError) as excinfo:
            appium_service.get_main_script(node='/usr/bin/node', npm=None)

        msg = str(excinfo.value)
        assert 'npm executable was not found in PATH' in msg
        assert 'main_script' in msg
        assert "Original error: Error: Cannot find module 'appium/build/lib/main.js'" in msg
        assert 'Require stack' not in msg
        assert '/secret/workspace' not in msg
        assert 'node:internal/modules' not in msg
        which.assert_called_once_with('npm')
        check_output.assert_called_once_with(
            ['/usr/bin/node', '-e', f'console.log(require.resolve("{appium_service.MAIN_SCRIPT_PATH}"))'],
            stderr=appium_service.sp.PIPE,
            env=None,
        )

    def test_get_main_script_raises_when_npm_available_and_node_resolve_fails(self, monkeypatch):
        err = appium_service.sp.CalledProcessError(
            1, ['node'], output=b'', stderr=b"Error: Cannot find module 'appium/build/lib/main.js'\n"
        )
        check_output = Mock(side_effect=[b'/global/node_modules\n', b'/local/node_modules\n', err])
        monkeypatch.setattr(appium_service.os.path, 'exists', lambda path: False)
        monkeypatch.setattr(appium_service.sp, 'check_output', check_output)

        with pytest.raises(AppiumServiceError) as excinfo:
            appium_service.get_main_script(node='/usr/bin/node', npm='/usr/bin/npm')

        msg = str(excinfo.value)
        assert 'not found via npm (/usr/bin/npm)' in msg
        assert "Original error: Error: Cannot find module 'appium/build/lib/main.js'" in msg

    def test_get_main_script_passes_env_to_npm_and_node_lookups(self, monkeypatch):
        monkeypatch.setattr(appium_service.os, 'environ', {'PATH': '/usr/bin'})
        custom_env = {'PATH': '/usr/bin', 'NODE_PATH': '/custom/node_modules'}
        check_output = Mock(side_effect=[b'/global/node_modules\n', b'/local/node_modules\n', b'/custom/main.js\n'])
        monkeypatch.setattr(appium_service.os.path, 'exists', lambda path: False)
        monkeypatch.setattr(appium_service.sp, 'check_output', check_output)

        result = appium_service.get_main_script(node='/usr/bin/node', npm='/usr/bin/npm', env=custom_env)

        assert result == '/custom/main.js'
        assert check_output.call_args_list == [
            call(['/usr/bin/npm', 'root', '-g'], env=custom_env),
            call(['/usr/bin/npm', 'root'], env=custom_env),
            call(
                ['/usr/bin/node', '-e', f'console.log(require.resolve("{appium_service.MAIN_SCRIPT_PATH}"))'],
                stderr=appium_service.sp.PIPE,
                env=custom_env,
            ),
        ]

    def test_start_forwards_env_to_get_main_script(self, monkeypatch):
        monkeypatch.setattr(appium_service.os, 'environ', {'PATH': '/usr/bin'})
        custom_env = {'PATH': '/usr/bin', 'NODE_PATH': '/custom/node_modules'}
        process = Mock()
        process.poll.return_value = None
        popen = Mock(return_value=process)
        check_output = Mock(return_value=b'/custom/node_modules/appium/build/lib/main.js\n')
        which = Mock(return_value=None)
        monkeypatch.setattr(appium_service.shutil, 'which', which)
        monkeypatch.setattr(appium_service.sp, 'check_output', check_output)
        monkeypatch.setattr(appium_service.sp, 'Popen', popen)

        service = AppiumService()
        service.start(node='/usr/bin/node', env=custom_env, timeout_ms=0)

        assert which.call_args_list == [call('npm', path='/usr/bin'), call('npm')]
        check_output.assert_called_once_with(
            ['/usr/bin/node', '-e', f'console.log(require.resolve("{appium_service.MAIN_SCRIPT_PATH}"))'],
            stderr=appium_service.sp.PIPE,
            env=custom_env,
        )
        assert popen.call_args.kwargs['args'] == ['/usr/bin/node', '/custom/node_modules/appium/build/lib/main.js']
        assert popen.call_args.kwargs['env'] == custom_env

    def test_get_main_script_preserves_parent_env_when_env_omits_path(self, monkeypatch):
        caller_env = {'ANDROID_HOME': '/opt/android-sdk'}
        expected_env = {
            'PATH': '/parent/bin',
            'npm_config_prefix': '/opt/npm-global',
            'ANDROID_HOME': '/opt/android-sdk',
        }
        check_output = Mock(side_effect=[b'/global/node_modules\n', b'/local/node_modules\n', b'/resolved/main.js\n'])
        monkeypatch.setattr(appium_service.os, 'environ', {'PATH': '/parent/bin', 'npm_config_prefix': '/opt/npm-global'})
        monkeypatch.setattr(appium_service.os.path, 'exists', lambda path: False)
        monkeypatch.setattr(appium_service.sp, 'check_output', check_output)

        result = appium_service.get_main_script(node='/usr/bin/node', npm='/usr/bin/npm', env=caller_env)

        assert result == '/resolved/main.js'
        assert caller_env == {'ANDROID_HOME': '/opt/android-sdk'}
        assert check_output.call_args_list == [
            call(['/usr/bin/npm', 'root', '-g'], env=expected_env),
            call(['/usr/bin/npm', 'root'], env=expected_env),
            call(
                ['/usr/bin/node', '-e', f'console.log(require.resolve("{appium_service.MAIN_SCRIPT_PATH}"))'],
                stderr=appium_service.sp.PIPE,
                env=expected_env,
            ),
        ]

    def test_start_uses_env_path_and_falls_back_to_parent_path(self, monkeypatch):
        caller_env = {'PATH': '/opt/android/platform-tools', 'ANDROID_HOME': '/opt/android-sdk'}
        expected_lookup_env = {
            'PATH': f'/opt/android/platform-tools{appium_service.os.pathsep}/usr/local/bin',
            'npm_config_prefix': '/opt/npm-global',
            'ANDROID_HOME': '/opt/android-sdk',
        }
        which = Mock(side_effect=[None, '/usr/local/bin/node', None, '/usr/local/bin/npm'])
        check_output = Mock(return_value=b'/usr/local/lib/node_modules\n')
        process = Mock()
        process.poll.return_value = None
        popen = Mock(return_value=process)
        monkeypatch.setattr(appium_service.os, 'environ', {'PATH': '/usr/local/bin', 'npm_config_prefix': '/opt/npm-global'})
        monkeypatch.setattr(appium_service.shutil, 'which', which)
        monkeypatch.setattr(appium_service.os.path, 'exists', lambda path: True)
        monkeypatch.setattr(appium_service.sp, 'check_output', check_output)
        monkeypatch.setattr(appium_service.sp, 'Popen', popen)

        AppiumService().start(env=caller_env, timeout_ms=0)

        assert which.call_args_list == [
            call('node', path='/opt/android/platform-tools'),
            call('node'),
            call('npm', path='/opt/android/platform-tools'),
            call('npm'),
        ]
        check_output.assert_called_once_with(['/usr/local/bin/npm', 'root', '-g'], env=expected_lookup_env)
        assert caller_env == {'PATH': '/opt/android/platform-tools', 'ANDROID_HOME': '/opt/android-sdk'}
        assert popen.call_args.kwargs['args'] == [
            '/usr/local/bin/node',
            appium_service.os.path.join('/usr/local/lib/node_modules', *appium_service.MAIN_SCRIPT_PATH.split('/')),
        ]
        assert popen.call_args.kwargs['env'] == caller_env

    def test_start_uses_env_path_when_executables_present(self, monkeypatch):
        caller_env = {'PATH': '/opt/node/bin'}
        expected_lookup_env = {'PATH': f'/opt/node/bin{appium_service.os.pathsep}/usr/bin'}
        which = Mock(side_effect=['/opt/node/bin/node', '/opt/node/bin/npm'])
        check_output = Mock(return_value=b'/opt/node/lib/node_modules\n')
        process = Mock()
        process.poll.return_value = None
        popen = Mock(return_value=process)
        monkeypatch.setattr(appium_service.os, 'environ', {'PATH': '/usr/bin'})
        monkeypatch.setattr(appium_service.shutil, 'which', which)
        monkeypatch.setattr(appium_service.os.path, 'exists', lambda path: True)
        monkeypatch.setattr(appium_service.sp, 'check_output', check_output)
        monkeypatch.setattr(appium_service.sp, 'Popen', popen)

        AppiumService().start(env=caller_env, timeout_ms=0)

        assert which.call_args_list == [
            call('node', path='/opt/node/bin'),
            call('npm', path='/opt/node/bin'),
        ]
        check_output.assert_called_once_with(['/opt/node/bin/npm', 'root', '-g'], env=expected_lookup_env)
        assert popen.call_args.kwargs['env'] == caller_env

    def test_get_main_script_merges_windows_env_case_insensitively(self, monkeypatch):
        parent_env = {'PATH': r'C:\Windows\System32', 'APPDATA': r'C:\Users\me\AppData\Roaming'}
        caller_env = {**parent_env, 'Path': r'C:\node22'}
        expected_lookup_env = {
            'APPDATA': r'C:\Users\me\AppData\Roaming',
            'Path': f'C:\\node22{appium_service.os.pathsep}C:\\Windows\\System32',
        }
        check_output = Mock(return_value=b'C:\\node22\\node_modules\n')
        monkeypatch.setattr(appium_service.sys, 'platform', 'win32')
        monkeypatch.setattr(appium_service.os, 'environ', parent_env)
        monkeypatch.setattr(appium_service.os.path, 'exists', lambda path: True)
        monkeypatch.setattr(appium_service.sp, 'check_output', check_output)

        appium_service.get_main_script(node=r'C:\node22\node.exe', npm=r'C:\node22\npm.cmd', env=caller_env)

        check_output.assert_called_once_with([r'C:\node22\npm.cmd', 'root', '-g'], env=expected_lookup_env)

    @pytest.mark.parametrize(
        ('platform', 'parent_env', 'caller_env', 'expected_lookup_env'),
        [
            (
                'linux',
                {'PATH': '/usr/bin'},
                {'PATH': '/usr/bin', 'NODE_OPTIONS': '--inspect-brk', 'ANDROID_HOME': '/opt/sdk'},
                {'PATH': '/usr/bin', 'ANDROID_HOME': '/opt/sdk'},
            ),
            (
                'linux',
                {'PATH': '/usr/bin', 'NODE_OPTIONS': '--max-old-space-size=4096'},
                {'PATH': '/usr/bin', 'NODE_OPTIONS': '--inspect-brk'},
                {'PATH': '/usr/bin', 'NODE_OPTIONS': '--max-old-space-size=4096'},
            ),
            (
                'win32',
                {'PATH': r'C:\node', 'NODE_OPTIONS': '--max-old-space-size=4096'},
                {'PATH': r'C:\node', 'node_options': '--inspect-brk'},
                {'PATH': r'C:\node', 'NODE_OPTIONS': '--max-old-space-size=4096'},
            ),
            (
                'win32',
                {'PATH': r'C:\node'},
                {'PATH': r'C:\node', 'Node_Options': '--inspect-brk'},
                {'PATH': r'C:\node'},
            ),
        ],
    )
    def test_get_main_script_keeps_parent_node_options_for_lookups(
        self, monkeypatch, platform, parent_env, caller_env, expected_lookup_env
    ):
        check_output = Mock(return_value=b'/usr/lib/node_modules\n')
        monkeypatch.setattr(appium_service.sys, 'platform', platform)
        monkeypatch.setattr(appium_service.os, 'environ', parent_env)
        monkeypatch.setattr(appium_service.os.path, 'exists', lambda path: True)
        monkeypatch.setattr(appium_service.sp, 'check_output', check_output)

        appium_service.get_main_script(node='/usr/bin/node', npm='/usr/bin/npm', env=caller_env)

        check_output.assert_called_once_with(['/usr/bin/npm', 'root', '-g'], env=expected_lookup_env)

    @pytest.mark.parametrize(
        ('stderr', 'expected_suffix'),
        [
            (
                b'node:internal/modules/cjs/loader:761\n'
                b'Error [ERR_PACKAGE_PATH_NOT_EXPORTED]: Package subpath is not defined\n'
                b'    at exportsNotFound (node:internal/modules/esm/resolve:304:10)\n',
                '\nOriginal error: Error [ERR_PACKAGE_PATH_NOT_EXPORTED]: Package subpath is not defined',
            ),
            (b'node: bad option: --foo\nsecond line\n', '\nOriginal error: node: bad option: --foo'),
            (b'', ''),
        ],
    )
    def test_get_main_script_formats_non_standard_or_empty_node_stderr(self, monkeypatch, stderr, expected_suffix):
        err = appium_service.sp.CalledProcessError(1, ['node'], output=b'', stderr=stderr)
        monkeypatch.setattr(appium_service.shutil, 'which', Mock(return_value=None))
        monkeypatch.setattr(appium_service.sp, 'check_output', Mock(side_effect=err))

        with pytest.raises(AppiumServiceError) as excinfo:
            appium_service.get_main_script(node='/usr/bin/node', npm=None)

        msg = str(excinfo.value)
        if expected_suffix:
            assert msg.endswith(expected_suffix)
        else:
            assert 'Original error:' not in msg

    @pytest.mark.parametrize(
        ('npm_kwarg', 'expect_npm_in_msg'),
        [({}, False), ({'npm': '/usr/bin/npm'}, True)],
    )
    def test_start_failure_message_only_includes_npm_when_supplied(self, monkeypatch, npm_kwarg, expect_npm_in_msg):
        process = Mock()
        process.poll.return_value = 1
        monkeypatch.setattr(appium_service.sp, 'Popen', Mock(return_value=process))

        with pytest.raises(AppiumServiceError) as excinfo:
            AppiumService().start(
                node='/usr/bin/node',
                main_script='/opt/appium/main.js',
                timeout_ms=0,
                stderr=appium_service.sp.DEVNULL,
                **npm_kwarg,
            )

        msg = str(excinfo.value)
        assert ("'npm' (/usr/bin/npm)" in msg) is expect_npm_in_msg
        assert "'npm' (None)" not in msg

    @pytest.mark.parametrize(
        ('status', 'expected_result', 'expected_elapsed', 'expected_requests'),
        [(200, True, 0.0, 1), (503, False, 5.0, 10)],
    )
    def test_is_listening_uses_five_second_polling_timeout(
        self, monkeypatch, status, expected_result, expected_elapsed, expected_requests
    ):
        process = Mock()
        process.poll.return_value = None
        monkeypatch.setattr(appium_service.sp, 'Popen', Mock(return_value=process))
        service = AppiumService()
        service.start(node='node', npm='npm', main_script='appium.js', timeout_ms=0)

        clock = Mock()
        clock.perf_counter.return_value = 0.0

        def advance_time(seconds):
            clock.perf_counter.return_value += seconds

        clock.sleep.side_effect = advance_time
        monkeypatch.setattr(appium_service, 'time', clock)

        connection = Mock()
        connection.request.return_value.status = status
        monkeypatch.setattr(appium_service.urllib3, 'PoolManager', Mock(return_value=connection))

        assert service.is_listening is expected_result
        assert clock.perf_counter.return_value == expected_elapsed
        assert (
            connection.request.call_args_list == [call('GET', 'http://127.0.0.1:4723/status', timeout=ANY)] * expected_requests
        )

    def test_is_service_listening_uses_get_when_server_rejects_head(self):
        received: list[tuple[str, str]] = []

        class StatusHandler(BaseHTTPRequestHandler):
            def do_HEAD(self) -> None:
                received.append(('HEAD', self.path))
                self.send_response(405)
                self.end_headers()

            def do_GET(self) -> None:
                received.append(('GET', self.path))
                body = b'{"value":{"ready":true}}'
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:
                return

        server = ThreadingHTTPServer(('127.0.0.1', 0), StatusHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f'http://127.0.0.1:{server.server_port}/status'
            assert is_service_listening(url, timeout=1.0) is True
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2.0)

        assert received == [('GET', '/status')]

    def test_is_service_listening_retries_get_until_ready(self, monkeypatch):
        clock = Mock()
        clock.perf_counter.return_value = 0.0

        def advance_time(seconds):
            clock.perf_counter.return_value += seconds

        clock.sleep.side_effect = advance_time
        monkeypatch.setattr(appium_service, 'time', clock)

        connection = Mock()
        connection.request.side_effect = [
            urllib3.exceptions.HTTPError('connection refused'),
            Mock(status=503),
            Mock(status=200),
        ]
        monkeypatch.setattr(appium_service.urllib3, 'PoolManager', Mock(return_value=connection))

        assert is_service_listening('http://127.0.0.1:4723/status', timeout=5.0) is True
        assert connection.request.call_args_list == [call('GET', 'http://127.0.0.1:4723/status', timeout=ANY)] * 3

    @pytest.mark.parametrize(('elapsed', 'status', 'sleep'), [(0.125, 503, 0.125), (0.375, 200, None)])
    def test_status_poll_respects_remaining_time(self, monkeypatch, elapsed, status, sleep):
        clock = Mock()
        clock.perf_counter.return_value = 0.0

        def advance_time(seconds):
            clock.perf_counter.return_value += seconds

        def get_status(*args, **kwargs):
            advance_time(elapsed)
            return Mock(status=status)

        clock.sleep.side_effect = advance_time
        monkeypatch.setattr(appium_service, 'time', clock)
        connection = Mock()
        connection.request.side_effect = get_status
        monkeypatch.setattr(appium_service.urllib3, 'PoolManager', Mock(return_value=connection))

        assert is_service_listening('http://127.0.0.1:4723/status', timeout=0.25) is False
        if sleep is None:
            clock.sleep.assert_not_called()
        else:
            clock.sleep.assert_called_once_with(sleep)
        connection.request.assert_called_once()
        assert connection.request.call_args.kwargs['timeout'].total == 0.25

    def test_is_service_listening_propagates_custom_validator_error(self, monkeypatch):
        connection = Mock()
        monkeypatch.setattr(appium_service.urllib3, 'PoolManager', Mock(return_value=connection))

        def fail_validator() -> None:
            raise AppiumStartupError()

        with pytest.raises(AppiumStartupError):
            is_service_listening('http://127.0.0.1:4723/status', timeout=5.0, custom_validator=fail_validator)

        connection.request.assert_not_called()

    def test_start_checks_the_port_before_launching_the_server(self, monkeypatch):
        popen = Mock()
        monkeypatch.setattr(appium_service.sp, 'Popen', popen)

        with pytest.raises(ValueError):
            AppiumService().start(node='node', main_script='appium.js', args=['--port=invalid'])

        popen.assert_not_called()

    def test_start_stops_the_server_when_the_status_check_is_interrupted(self, monkeypatch):
        process = Mock()
        process.poll.return_value = None
        process.communicate.return_value = (None, None)
        monkeypatch.setattr(appium_service.sp, 'Popen', Mock(return_value=process))
        monkeypatch.setattr(appium_service, 'is_service_listening', Mock(side_effect=KeyboardInterrupt))
        service = AppiumService()

        with pytest.raises(KeyboardInterrupt):
            service.start(node='node', main_script='appium.js')

        process.terminate.assert_called_once_with()
        assert not service.is_running

    @pytest.mark.parametrize('cleanup_error', [KeyboardInterrupt, OSError])
    def test_start_preserves_the_polling_error_if_cleanup_fails(self, monkeypatch, cleanup_error):
        original = KeyboardInterrupt()
        process = Mock()
        process.poll.return_value = None
        process.communicate.side_effect = cleanup_error
        monkeypatch.setattr(appium_service.sp, 'Popen', Mock(return_value=process))
        monkeypatch.setattr(appium_service, 'is_service_listening', Mock(side_effect=original))
        service = AppiumService()

        with pytest.raises(KeyboardInterrupt) as exc_info:
            service.start(node='node', main_script='appium.js')

        assert exc_info.value is original
        process.assert_has_calls([call.kill(), call.wait(timeout=appium_service.STOP_TIMEOUT_SEC)])
        assert not service.is_running

    def test_stop_preserves_the_interrupt_if_wait_after_kill_times_out(self, monkeypatch):
        process = Mock()
        process.poll.return_value = None
        process.communicate.side_effect = KeyboardInterrupt
        process.wait.side_effect = appium_service.sp.TimeoutExpired('appium', 1)
        monkeypatch.setattr(appium_service.sp, 'Popen', Mock(return_value=process))
        service = AppiumService()
        service.start(node='node', main_script='appium.js', timeout_ms=0)

        with pytest.raises(KeyboardInterrupt):
            service.stop(timeout=1)

        process.assert_has_calls([call.kill(), call.wait(timeout=1)])
        assert not service.is_running

    @pytest.mark.parametrize(
        'url',
        ['http://127.0.0.1:70000/status', 'http://localhost:4723:4723/status'],
    )
    def test_is_service_listening_returns_false_for_unparsable_url(self, url):
        assert is_service_listening(url, timeout=0.2) is False
        assert is_service_listening(url, timeout=0.2, verify_certificate=False) is False

    def test_start_with_unparsable_status_url_raises_service_error(self, monkeypatch):
        process = Mock()
        process.poll.return_value = None
        process.communicate.return_value = (b'', b'')
        monkeypatch.setattr(appium_service.sp, 'Popen', Mock(return_value=process))

        with pytest.raises(AppiumServiceError, match='Appium server has started but is not listening'):
            AppiumService().start(
                node='node',
                npm='npm',
                main_script='appium.js',
                args=['--port', '70000'],
                timeout_ms=200,
            )

        process.terminate.assert_called()

    @pytest.mark.parametrize(
        ('poll_result', 'is_service_listening', 'expected_message'),
        [
            (None, Mock(return_value=False), 'Appium server has started but is not listening'),
            (1, Mock(side_effect=appium_service.AppiumStartupError), 'Appium server process is unable to start'),
        ],
    )
    def test_start_failure_terminates_process_before_reading_stderr(
        self, monkeypatch, poll_result, is_service_listening, expected_message
    ):
        process = Mock()
        process.poll.return_value = poll_result
        process.communicate.return_value = (b'', b'startup error details')
        monkeypatch.setattr(appium_service.sp, 'Popen', Mock(return_value=process))
        monkeypatch.setattr(appium_service, 'is_service_listening', is_service_listening)

        with pytest.raises(AppiumServiceError, match=expected_message) as excinfo:
            AppiumService().start(
                node='node', npm='npm', main_script='appium.js', timeout_ms=1000, stderr=appium_service.sp.PIPE
            )

        assert "Original error: b'startup error details'" in str(excinfo.value)
        # Reading stderr of a process that is still running blocks until the process exits
        process.stderr.read.assert_not_called()
        method_names = [name for name, _, _ in process.method_calls]
        assert method_names.index('terminate') < method_names.index('communicate')

    @pytest.mark.parametrize(
        ('communicate_results', 'expected_error'),
        [
            (
                [appium_service.sp.TimeoutExpired('appium', 5.5), (b'', b'startup error details')],
                "b'startup error details'",
            ),
            (
                [
                    appium_service.sp.TimeoutExpired('appium', 5.5),
                    appium_service.sp.TimeoutExpired('appium', 5.5, stderr=b'partial error details'),
                ],
                "b'partial error details'",
            ),
        ],
    )
    @pytest.mark.parametrize('platform', ['win32', 'linux'])
    def test_start_failure_keeps_stderr_if_process_ignores_terminate(
        self, monkeypatch, platform, communicate_results, expected_error
    ):
        process = Mock()
        process.poll.return_value = None
        process.communicate.side_effect = communicate_results

        def kill(*args, **kwargs):
            process.poll.return_value = -9

        process.kill.side_effect = kill
        taskkill = Mock(side_effect=kill)
        monkeypatch.setattr(appium_service.sys, 'platform', platform)
        monkeypatch.setattr(appium_service.sp, 'call', taskkill)
        monkeypatch.setattr(appium_service.sp, 'Popen', Mock(return_value=process))
        monkeypatch.setattr(appium_service, 'is_service_listening', Mock(return_value=False))

        with pytest.raises(AppiumServiceError, match='Appium server has started but is not listening') as excinfo:
            AppiumService().start(
                node='node', npm='npm', main_script='appium.js', timeout_ms=1000, stderr=appium_service.sp.PIPE
            )

        assert f'Original error: {expected_error}' in str(excinfo.value)
        if platform == 'win32':
            taskkill.assert_called_once_with(['taskkill', '/f', '/pid', str(process.pid)])
            process.kill.assert_not_called()
        else:
            process.kill.assert_called_once()
            taskkill.assert_not_called()

    @pytest.mark.parametrize('platform', ['win32', 'linux'])
    @pytest.mark.parametrize('timeouts', [0, 1, 2])
    def test_stop_cleans_up_after_termination(self, monkeypatch, platform, timeouts):
        process = Mock()
        process.poll.return_value = None
        process.communicate.side_effect = [appium_service.sp.TimeoutExpired('appium', 1)] * timeouts + [(b'', b'')]
        taskkill = Mock()
        monkeypatch.setattr(appium_service.sys, 'platform', platform)
        monkeypatch.setattr(appium_service.sp, 'call', taskkill)
        monkeypatch.setattr(appium_service.sp, 'Popen', Mock(return_value=process))
        service = AppiumService()
        service.start(node='node', npm='npm', main_script='appium.js', timeout_ms=0)

        assert service.stop(timeout=1) is True

        process.terminate.assert_called_once()
        assert process.communicate.call_args_list == [call(timeout=1)] * (1 if timeouts == 0 else 2)
        if timeouts and platform == 'win32':
            taskkill.assert_called_once_with(['taskkill', '/f', '/pid', str(process.pid)])
            process.kill.assert_not_called()
        elif timeouts:
            process.kill.assert_called_once()
            taskkill.assert_not_called()
        else:
            process.kill.assert_not_called()
            taskkill.assert_not_called()
        assert not service.is_running
        assert service._cmd is None
        assert service.stop() is False
        process.terminate.assert_called_once()
