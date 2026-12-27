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

from datetime import timedelta
from typing import Any

import pytest

import appium.drivers.xcuitest.options as options_pkg
from appium.drivers.xcuitest import XCUITestOptions
from appium_testkit.option_contract import OptionContract

CONTRACT = OptionContract(
    options_pkg,
    wire_keys={
        'auto_web_view': 'appium:autoWebview',
        'show_ios_log': 'appium:showIOSLog',
        'use_json_source': 'appium:useJSONSource',
        'custom_ssl_cert': 'appium:customSSLCert',
        'prebuilt_wda_path': 'appium:prebuiltWDAPath',
        'updated_wda_bundle_id': 'appium:updatedWDABundleId',
        'use_new_wda': 'appium:useNewWDA',
        'use_prebuilt_wda': 'appium:usePrebuiltWDA',
        'use_preinstalled_wda': 'appium:usePreinstalledWDA',
    },
)


@pytest.mark.parametrize('mixin', CONTRACT.mixins, ids=lambda cls: cls.__name__)
def test_option(mixin: type) -> None:
    CONTRACT.check_option(mixin)


@pytest.mark.parametrize('options_class', CONTRACT.classes, ids=lambda cls: cls.__name__)
def test_options_class(options_class: type) -> None:
    CONTRACT.check_options_class(options_class)


def test_command_timeouts_accepts_a_timedelta_or_milliseconds() -> None:
    options = XCUITestOptions()
    options.command_timeouts = timedelta(seconds=3)
    assert options.to_capabilities()['appium:commandTimeouts'] == '3000'
    assert options.command_timeouts == timedelta(seconds=3)
    options.command_timeouts = 2500
    assert options.command_timeouts == timedelta(milliseconds=2500)


def test_command_timeouts_keeps_the_milliseconds_of_each_timedelta_of_a_dict():
    # the dict form converts each value on its own
    value = {'default': timedelta(seconds=2), 'findElement': timedelta(milliseconds=32300)}
    options = XCUITestOptions()
    options.command_timeouts = value
    assert options.to_capabilities()['appium:commandTimeouts'] == {'default': 2000, 'findElement': 32300}
    assert options.command_timeouts == value
    assert XCUITestOptions().load_capabilities(options.to_capabilities()).command_timeouts == value


@pytest.mark.parametrize(
    ('raw', 'expected'),
    [
        (
            '{"findElement": 40000, "default": 120000}',
            {'findElement': timedelta(seconds=40), 'default': timedelta(seconds=120)},
        ),
        ('  {"default": 5000}  ', {'default': timedelta(seconds=5)}),
        ('{}', {}),
        ('5000', timedelta(seconds=5)),
    ],
)
def test_command_timeouts_parses_json_object_and_scalar_strings(raw, expected):
    options = XCUITestOptions().load_capabilities({'appium:commandTimeouts': raw})
    assert options.command_timeouts == expected


def test_command_timeouts_rejects_invalid_json_string():
    options = XCUITestOptions().load_capabilities({'appium:commandTimeouts': '{invalid'})
    with pytest.raises(ValueError):
        _ = options.command_timeouts


def test_permissions_are_a_json_string() -> None:
    options = XCUITestOptions()
    options.permissions = {'com.apple.mobilecal': {'calendar': 'YES'}}
    assert options.to_capabilities()['appium:permissions'] == '{"com.apple.mobilecal": {"calendar": "YES"}}'
    assert options.permissions == {'com.apple.mobilecal': {'calendar': 'YES'}}


def test_wait_for_idle_timeout_is_sent_in_seconds() -> None:
    options = XCUITestOptions()
    options.wait_for_idle_timeout = 1.5
    assert options.wait_for_idle_timeout == timedelta(seconds=1.5)
    options.wait_for_idle_timeout = timedelta(milliseconds=500)
    assert options.to_capabilities()['appium:waitForIdleTimeout'] == 0.5


@pytest.mark.parametrize(
    'prop_name, value, wire_key',
    [
        ('ignored_webview_bundle_ids', ['com.apple.amsengagementd'], 'appium:ignoredWebviewBundleIds'),
        ('native_web_tap_strict', True, 'appium:nativeWebTapStrict'),
        ('safari_allow_popups', True, 'appium:safariAllowPopups'),
        ('safari_global_preferences', {'ShowTabBar': 0}, 'appium:safariGlobalPreferences'),
        ('send_key_strategy', 'oneByOne', 'appium:sendKeyStrategy'),
        ('show_safari_console_log', True, 'appium:showSafariConsoleLog'),
        ('show_safari_network_log', True, 'appium:showSafariNetworkLog'),
        ('skip_trigger_input_event_after_sendkeys', True, 'appium:skipTriggerInputEventAfterSendkeys'),
        ('webview_atom_wait_timeout', timedelta(seconds=5), 'appium:webviewAtomWaitTimeout'),
    ],
)
def test_web_context_options_are_available_in_xcuitest(prop_name: str, value: Any, wire_key: str) -> None:
    options = XCUITestOptions()
    assert getattr(options, prop_name) is None
    setattr(options, prop_name, value)
    assert getattr(options, prop_name) == value
    assert options.to_capabilities()[wire_key] == (5000 if isinstance(value, timedelta) else value)
