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

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from appium.options.common.supports_capabilities import SupportsCapabilities

__all__ = ['FLUTTER', 'FlutterConfig', 'FlutterContext', 'FlutterOption']

FLUTTER = 'appium:flutter'


class FlutterContext:
    """Contexts of a session with the plugin, for `driver.switch_to.context(...)`."""

    FLUTTER = 'FLUTTER'
    NATIVE_APP = 'NATIVE_APP'


@dataclass(frozen=True)
class FlutterConfig:
    """The object form of the `appium:flutter` capability; unset fields are left out.

    Attributes:
        vm_service_port: Dart VM service port to pin at launch. A free port per session by default.
        vm_service_url: Attach to a running VM service (`ws:`, `wss:`, `http:` or `https:` URL).
            Cannot be combined with `vm_service_port`.
        connect_timeout: One deadline in ms for discovery, connect and isolate selection (60000 by default).
        isolate_id: Isolate to use; by default the one that has `ext.flutter.driver`.
        app_id: Package or bundle id of the app; the one of the host driver by default.
        initial_context: `FlutterContext.FLUTTER` (default) or `FlutterContext.NATIVE_APP`.
        adb_port: Android only: adb server port.
        remote_adb_host: Android only: adb server host.
    """

    vm_service_port: int | None = None
    vm_service_url: str | None = None
    connect_timeout: int | None = None
    isolate_id: str | None = None
    app_id: str | None = None
    initial_context: str | None = None
    adb_port: int | None = None
    remote_adb_host: str | None = None

    def __post_init__(self) -> None:
        if self.vm_service_port is not None and self.vm_service_url is not None:
            raise ValueError('vm_service_port cannot be combined with vm_service_url')

    def to_dict(self) -> dict[str, Any]:
        names = {
            'vm_service_port': 'vmServicePort',
            'vm_service_url': 'vmServiceUrl',
            'connect_timeout': 'connectTimeout',
            'isolate_id': 'isolateId',
            'app_id': 'appId',
            'initial_context': 'initialContext',
            'adb_port': 'adbPort',
            'remote_adb_host': 'remoteAdbHost',
        }
        return {names[k]: v for k, v in vars(self).items() if v is not None}


class FlutterOption(SupportsCapabilities):
    """The `appium:flutter` capability, which opts a UiAutomator2 or XCUITest session in to the Flutter plugin.

    Add it to the options class of the host driver::

        class FlutterAndroidOptions(UiAutomator2Options, FlutterOption): ...
    """

    @property
    def flutter(self) -> bool | dict[str, Any] | None:
        """`True` or the options of the plugin, `None` if the capability is not set."""
        return self.get_capability(FLUTTER)

    @flutter.setter
    def flutter(self, value: bool | FlutterConfig | Mapping[str, Any] | None) -> None:
        """Opts in with `True`, or with a `FlutterConfig` (or its raw mapping); `None` removes the capability."""
        if isinstance(value, FlutterConfig):
            value = value.to_dict()
        elif isinstance(value, Mapping):
            value = dict(value)
        self.set_capability(FLUTTER, value)
