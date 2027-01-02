# Licensed to the Software Freedom Conservancy (SFC) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The SFC licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

import copy
from collections.abc import Callable
from typing import Any, TypeVar

from selenium.webdriver.common.options import BaseOptions
from selenium.webdriver.common.proxy import Proxy

from .automation_name_option import AutomationNameOption
from .browser_name_option import BROWSER_NAME, BrowserNameOption
from .event_timings_option import EventTimingsOption
from .full_reset_option import FullResetOption
from .new_command_timeout_option import NewCommandTimeoutOption
from .no_reset_option import NoResetOption
from .print_page_source_on_find_failure_option import PrintPageSourceOnFindFailureOption

APPIUM_PREFIX = 'appium:'
T = TypeVar('T', bound='AppiumOptions')
PLATFORM_NAME = 'platformName'
_PROXY = 'proxy'


class AppiumOptions(
    BaseOptions,
    BrowserNameOption,
    AutomationNameOption,
    EventTimingsOption,
    PrintPageSourceOnFindFailureOption,
    NoResetOption,
    FullResetOption,
    NewCommandTimeoutOption,
):
    _caps: dict
    W3C_CAPABILITY_NAMES = frozenset(
        [
            'acceptInsecureCerts',
            BROWSER_NAME,
            'browserVersion',
            PLATFORM_NAME,
            'pageLoadStrategy',
            _PROXY,
            'setWindowRect',
            'timeouts',
            'unhandledPromptBehavior',
            'strictFileInteractability',  # WebDriver spec v2 https://www.w3.org/TR/webdriver2/
            'userAgent',  # WebDriver spec v2 https://www.w3.org/TR/webdriver2/
            'webSocketUrl',  # WebDriver BiDi
        ]
    )
    _OSS_W3C_CONVERSION = {
        'acceptSslCerts': 'acceptInsecureCerts',
        'version': 'browserVersion',
        'platform': PLATFORM_NAME,
    }

    # noinspection PyMissingConstructor
    def __init__(self) -> None:
        self._caps = self.default_capabilities
        # FIXME: https://github.com/SeleniumHQ/selenium/issues/10755
        self._ignore_local_proxy = False
        # Read by the inherited BaseOptions.proxy property
        self._proxy: Proxy | None = None  # type: ignore[assignment]

    def set_capability(self: T, name: str, value: Any) -> T:  # type: ignore[override]
        """Sets a capability value, or removes it when ``value`` is ``None``.

        Setting or clearing a vendor-prefixed capability (``<vendor>:<cap>`` or
        ``appium:<vendor>:<cap>``) also drops its opposing alias, and setting an
        ``appium:``-prefixed bare capability drops any bare default entry.
        """
        w3c_name = self._normalize_capability_name(name)
        if w3c_name.startswith(APPIUM_PREFIX):
            # Default capabilities are stored under their bare names, e.g. 'automationName'.
            # Drop the bare entry, otherwise get_capability keeps returning the default.
            # Vendor-prefixed names (e.g. 'ms:waitForAppLaunch') also alias their
            # 'appium:'-prefixed form, so drop the counterpart to avoid stale or duplicate keys.
            # Standard W3C names such as 'platformName', and legacy names that as_w3c converts
            # to W3C names, such as 'platform', are separate capabilities.
            bare_name = w3c_name[len(APPIUM_PREFIX) :]
            if self._is_bare_appium_name(bare_name) or self._is_vendor_prefixed_name(bare_name):
                self._caps.pop(bare_name, None)
        elif self._is_vendor_prefixed_name(w3c_name):
            self._caps.pop(f'{APPIUM_PREFIX}{w3c_name}', None)
        if value is None:
            if w3c_name in self._caps:
                del self._caps[w3c_name]
        else:
            self._caps[w3c_name] = value
        return self

    def get_capability(self, name: str) -> Any:
        """Fetches capability value or None if the capability is not set.

        Resolution order:
        - Exact key match first.
        - ``appium:<name>`` also falls back to ``<name>`` when ``<name>`` is a bare
          Appium name (not W3C, not legacy-converted, and without ``:``) or a
          non-Appium vendor-prefixed name (such as ``ms:*``).
        - Standard W3C names are not aliased to their ``appium:`` form.
        - Non-W3C names (including vendor-prefixed names such as ``ms:*``) fall back to
          their ``appium:``-prefixed key.
        """
        if name in self._caps:
            return self._caps[name]
        if name.startswith(APPIUM_PREFIX):
            bare_name = name[len(APPIUM_PREFIX) :]
            if self._is_bare_appium_name(bare_name) or self._is_vendor_prefixed_name(bare_name):
                return self._caps.get(bare_name)
            return None
        if name in self.W3C_CAPABILITY_NAMES:
            return None
        return self._caps.get(f'{APPIUM_PREFIX}{name}')

    def load_capabilities(self: T, caps: dict[str, Any]) -> T:
        """Sets multiple capabilities.

        When both an ``appium:``-prefixed key and its bare or vendor-prefixed alias
        are present, the non-``None`` ``appium:``-prefixed key takes precedence
        regardless of key order.
        """

        def canonical_key(name: str) -> str:
            if self._is_vendor_prefixed_name(name):
                return f'{APPIUM_PREFIX}{name}'
            return self._normalize_capability_name(name)

        for name, value in self._resolve_canonical_capabilities(caps, canonical_key).values():
            if name == _PROXY:
                self._load_proxy_capability(value)
            else:
                self.set_capability(name, value)
        return self

    @staticmethod
    def as_w3c(capabilities: dict) -> dict:
        """
        Formats given capabilities to a valid W3C session request object.

        When both a canonical W3C or ``appium:``-prefixed key and its legacy or bare
        alias are present, the non-``None`` canonical key takes precedence regardless of
        key order.

        Args:
            capabilities: Capabilities mapping

        Returns:
            W3C session request object
        """

        def process_key(k: str) -> str:
            return AppiumOptions._normalize_capability_name(AppiumOptions._OSS_W3C_CONVERSION.get(k, k))

        copied = copy.deepcopy(capabilities)
        processed_caps = {
            w3c_key: value for w3c_key, (_, value) in AppiumOptions._resolve_canonical_capabilities(copied, process_key).items()
        }
        return {'capabilities': {'firstMatch': [{}], 'alwaysMatch': processed_caps}}

    def to_w3c(self) -> dict:
        """
        Formats the instance to a valid W3C session request object

        :return: W3C session request object
        """
        return self.as_w3c(self.to_capabilities())

    def to_capabilities(self) -> dict:
        return copy.copy(self._caps)

    @property
    def default_capabilities(self) -> dict:
        return {}

    def _load_proxy_capability(self, value: Any) -> None:
        if isinstance(value, Proxy):
            capabilities = value.to_capabilities()
            self.set_capability(_PROXY, capabilities)
            self._proxy = value
            return
        if isinstance(value, dict):
            try:
                proxy: Proxy | None = Proxy(value)
            except Exception:
                proxy = None
            self.set_capability(_PROXY, value)
            self._proxy = proxy
            return
        self.set_capability(_PROXY, value)
        self._proxy = None

    @staticmethod
    def _resolve_canonical_capabilities(
        caps: dict[str, Any], normalize_key: Callable[[str], str]
    ) -> dict[str, tuple[str, Any]]:
        selected: dict[str, tuple[str, Any]] = {}
        for name, value in caps.items():
            w3c_name = normalize_key(name)
            if (w3c_name == name or caps.get(w3c_name) is None) and (value is not None or w3c_name not in selected):
                selected[w3c_name] = (name, value)
        return selected

    @classmethod
    def _normalize_capability_name(cls, name: str) -> str:
        return name if name in cls.W3C_CAPABILITY_NAMES or ':' in name else f'{APPIUM_PREFIX}{name}'

    @classmethod
    def _is_bare_appium_name(cls, name: str) -> bool:
        """Returns True if ``name`` is a bare Appium capability name
        (not a W3C standard name, not a legacy-converted name, and containing no ``:``).
        """
        return name not in cls.W3C_CAPABILITY_NAMES and name not in cls._OSS_W3C_CONVERSION and ':' not in name

    @classmethod
    def _is_vendor_prefixed_name(cls, name: str) -> bool:
        """Returns True if ``name`` is a non-Appium vendor-prefixed capability name
        (``<vendor>:<cap>``, such as ``ms:waitForAppLaunch``).
        """
        vendor, sep, cap = name.partition(':')
        return bool(vendor and sep and cap) and not name.startswith(APPIUM_PREFIX)
