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

__all__ = ['DETOX', 'DetoxConfig', 'DetoxContext', 'DetoxOption']

DETOX = 'appium:detox'


class DetoxContext:
    """Contexts of a session with the plugin, for `driver.switch_to.context(...)`."""

    DETOX = 'DETOX'
    NATIVE_APP = 'NATIVE_APP'


@dataclass(frozen=True)
class DetoxConfig:
    """The object form of the `appium:detox` capability; unset fields are left out.

    Attributes:
        connect_timeout: ms to wait for the app to connect when switching to `DETOX` (30000 by default).
        port: Port of the local server the app connects to (a free one by default).
        max_timer_wait: Longest timer (ms) of the app that Detox waits for.
        blacklist_urls: Patterns of the URLs whose requests Detox does not wait for.
        sync_disabled: Turns the synchronization of Detox off.
    """

    connect_timeout: int | None = None
    port: int | None = None
    max_timer_wait: int | None = None
    blacklist_urls: list[str] | None = None
    sync_disabled: bool | None = None

    def to_dict(self) -> dict[str, Any]:
        """The capability object: unset fields are left out, the sync fields are nested under `syncSettings`."""
        sync = {
            'maxTimerWait': self.max_timer_wait,
            'blacklistURLs': self.blacklist_urls,
            'disabled': self.sync_disabled,
        }
        values = {
            'connectTimeout': self.connect_timeout,
            'port': self.port,
            'syncSettings': {k: v for k, v in sync.items() if v is not None} or None,
        }
        return {k: v for k, v in values.items() if v is not None}


class DetoxOption(SupportsCapabilities):
    """The `appium:detox` capability, which adds the `DETOX` context to an XCUITest simulator session.

    Add it to the XCUITest options class::

        class DetoxOptions(XCUITestOptions, DetoxOption): ...
    """

    @property
    def detox(self) -> bool | dict[str, Any] | None:
        """`True` or the options of the plugin, `None` if the capability is not set."""
        return self.get_capability(DETOX)

    @detox.setter
    def detox(self, value: bool | DetoxConfig | Mapping[str, Any] | None) -> None:
        """Opts in with `True`, or with a `DetoxConfig` (or its raw mapping); `False` or `None` removes the capability."""
        if isinstance(value, DetoxConfig):
            value = value.to_dict()
        elif isinstance(value, Mapping):
            value = dict(value)
        elif value is False:
            value = None  # the plugin refuses `false`
        self.set_capability(DETOX, value)
