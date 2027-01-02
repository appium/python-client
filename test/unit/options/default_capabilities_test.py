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

import pytest

from appium.options.android import EspressoOptions, UiAutomator2Options
from appium.options.common.base import AppiumOptions
from appium.options.flutter_integration import FlutterOptions
from appium.options.gecko import GeckoOptions
from appium.options.ios import SafariOptions, XCUITestOptions
from appium.options.mac import Mac2Options
from appium.options.windows import WincoreOptions, WindowsOptions

OPTIONS_WITH_DEFAULTS = [
    (EspressoOptions, 'Espresso', 'Android'),
    (UiAutomator2Options, 'UIAutomator2', 'Android'),
    (FlutterOptions, 'FlutterIntegration', None),
    (GeckoOptions, 'Gecko', None),
    (SafariOptions, 'Safari', 'iOS'),
    (XCUITestOptions, 'XCUITest', 'iOS'),
    (Mac2Options, 'Mac2', 'Mac'),
    (WindowsOptions, 'Windows', 'Windows'),
    (WincoreOptions, 'Wincore', 'windows'),
]


@pytest.mark.parametrize('options_class, automation_name, platform_name', OPTIONS_WITH_DEFAULTS)
def test_default_capabilities_are_unchanged(options_class, automation_name, platform_name):
    expected = {'automationName': automation_name}
    if platform_name is not None:
        expected['platformName'] = platform_name
    expected_w3c = {f'appium:{name}' if name == 'automationName' else name: value for name, value in expected.items()}

    options = options_class()

    assert options.to_capabilities() == expected
    assert options.automation_name == automation_name
    assert options.get_capability('appium:automationName') == automation_name
    assert options.to_w3c() == {'capabilities': {'firstMatch': [{}], 'alwaysMatch': expected_w3c}}


@pytest.mark.parametrize('options_class, automation_name, platform_name', OPTIONS_WITH_DEFAULTS)
def test_automation_name_setter_replaces_default(options_class, automation_name, platform_name):
    options = options_class()
    options.automation_name = 'Custom'

    assert options.automation_name == 'Custom'
    assert options.get_capability('appium:automationName') == 'Custom'
    assert 'automationName' not in options.to_capabilities()
    assert options.to_w3c()['capabilities']['alwaysMatch']['appium:automationName'] == 'Custom'


def test_automation_name_can_be_removed():
    options = UiAutomator2Options()
    options.automation_name = None

    assert options.automation_name is None
    assert options.get_capability('appium:automationName') is None
    assert options.to_capabilities() == {'platformName': 'Android'}


def test_loaded_prefixed_capability_replaces_default():
    options = XCUITestOptions().load_capabilities({'appium:automationName': 'Safari'})

    assert options.automation_name == 'Safari'
    assert options.to_capabilities() == {'appium:automationName': 'Safari', 'platformName': 'iOS'}


@pytest.mark.parametrize('value', [None, 'Other'])
def test_prefixed_w3c_name_does_not_touch_standard_capability(value):
    options = UiAutomator2Options()
    options.set_capability('appium:platformName', value)

    assert options.to_w3c()['capabilities']['alwaysMatch']['platformName'] == 'Android'
    assert options.to_capabilities()['platformName'] == 'Android'


@pytest.mark.parametrize(
    ('legacy_name', 'w3c_name', 'value'),
    [
        ('platform', 'platformName', 'Android'),
        ('version', 'browserVersion', '120'),
        ('acceptSslCerts', 'acceptInsecureCerts', True),
    ],
)
def test_prefixed_legacy_name_does_not_touch_converted_capability(legacy_name, w3c_name, value):
    class LegacyDefaultsOptions(AppiumOptions):
        @property
        def default_capabilities(self) -> dict:
            return {legacy_name: value}

    options = LegacyDefaultsOptions()
    assert options.get_capability(f'appium:{legacy_name}') is None
    options.set_capability(f'appium:{legacy_name}', None)

    assert options.to_w3c()['capabilities']['alwaysMatch'][w3c_name] == value


def test_get_capability_resolves_vendor_aliases_and_keeps_w3c_separate():
    options = UiAutomator2Options()
    assert options.get_capability('appium:platformName') is None

    options.set_capability('platformName', None)
    options.set_capability('appium:platformName', 'Other')
    assert options.get_capability('platformName') is None
    assert options.get_capability('appium:platformName') == 'Other'

    options.set_capability('vendor:flag', True)
    options.set_capability('appium:vendor:other', True)
    assert options.get_capability('appium:vendor:flag') is True
    assert options.get_capability('vendor:other') is True

    win_options = WindowsOptions().load_capabilities({'appium:ms:waitForAppLaunch': 2500})
    assert win_options.wait_for_app_launch == timedelta(seconds=2500)


def test_get_capability_reads_falsy_bare_defaults_and_set_legacy_keys():
    class FalsyDefaultsOptions(AppiumOptions):
        @property
        def default_capabilities(self) -> dict:
            return {'noReset': False, 'newCommandTimeout': 0}

    options = FalsyDefaultsOptions()
    assert options.get_capability('appium:noReset') is False
    assert options.get_capability('appium:newCommandTimeout') == 0

    options.set_capability('platform', 'Android')
    assert options.get_capability('platform') == 'Android'
    assert options.get_capability('appium:platform') == 'Android'


@pytest.mark.parametrize(
    ('options_class', 'cap_name', 'attr_name', 'initial', 'override', 'expected'),
    [
        (WindowsOptions, 'ms:waitForAppLaunch', 'wait_for_app_launch', 25, 10, timedelta(seconds=10)),
        (SafariOptions, 'safari:useSimulator', 'use_simulator', True, False, False),
        (GeckoOptions, 'moz:firefoxOptions', 'firefox_options', {'args': ['-headless']}, {'args': []}, {'args': []}),
    ],
)
def test_vendor_prefixed_setter_replaces_and_clears_appium_prefixed_alias(
    options_class, cap_name, attr_name, initial, override, expected
):
    prefixed = f'appium:{cap_name}'
    options = options_class().load_capabilities({prefixed: initial})
    setattr(options, attr_name, override)
    assert getattr(options, attr_name) == expected
    assert options.get_capability(prefixed) == override
    assert prefixed not in options.to_capabilities()
    assert options.to_w3c()['capabilities']['alwaysMatch'][cap_name] == override

    loaded = options_class().load_capabilities({prefixed: initial})
    setattr(loaded, attr_name, None)
    assert getattr(loaded, attr_name) is None
    assert {cap_name, prefixed}.isdisjoint(loaded.to_w3c()['capabilities']['alwaysMatch'])


def test_appium_prefixed_vendor_capability_replaces_and_clears_unprefixed_alias():
    options = SafariOptions()
    options.use_simulator = True
    options.load_capabilities({'appium:safari:useSimulator': False})
    assert options.use_simulator is False
    assert 'safari:useSimulator' not in options.to_capabilities()
    assert options.to_w3c()['capabilities']['alwaysMatch']['appium:safari:useSimulator'] is False

    options.set_capability('safari:useSimulator', True).set_capability('appium:safari:useSimulator', None)
    assert options.use_simulator is None
    assert {'safari:useSimulator', 'appium:safari:useSimulator'}.isdisjoint(options.to_capabilities())


def test_double_appium_prefix_and_malformed_colon_names_stay_separate():
    malformed = {'appium::emptyVendor': 1, ':emptyVendor': 2, 'appium:emptyCap:': 3, 'emptyCap:': 4}
    caps = {'appium:customCap': 'kept', 'appium:appium:customCap': 'nested', **malformed}
    options = AppiumOptions().load_capabilities(caps)
    assert options.set_capability('appium:appium:customCap', None).get_capability('appium:customCap') == 'kept'
    assert options.get_capability('appium:appium:customCap') is None
    options.set_capability('appium:appium:customCap', 'nested').set_capability('appium:customCap', None)
    assert options.to_capabilities() == {'appium:appium:customCap': 'nested', **malformed}


@pytest.mark.parametrize(
    ('canonical_key', 'alias_key', 'canonical_value', 'alias_value', 'expected_value'),
    [
        ('platformName', 'platform', 'iOS', 'Android', 'iOS'),
        ('browserVersion', 'version', '120', '119', '120'),
        ('acceptInsecureCerts', 'acceptSslCerts', True, False, True),
        ('appium:automationName', 'automationName', 'XCUITest', 'UIAutomator2', 'XCUITest'),
        ('appium:noReset', 'noReset', False, True, False),
        ('appium:udid', 'udid', None, 'abc', 'abc'),
        ('platformName', 'platform', None, 'Android', 'Android'),
        ('appium:udid', 'udid', None, None, None),
    ],
)
def test_as_w3c_prefers_non_none_canonical_key_over_alias(
    canonical_key, alias_key, canonical_value, alias_value, expected_value
):
    canonical_first = AppiumOptions.as_w3c({canonical_key: canonical_value, alias_key: alias_value})
    alias_first = AppiumOptions.as_w3c({alias_key: alias_value, canonical_key: canonical_value})

    assert canonical_first['capabilities']['alwaysMatch'] == {canonical_key: expected_value}
    assert alias_first['capabilities']['alwaysMatch'] == {canonical_key: expected_value}


@pytest.mark.parametrize(
    ('canonical_key', 'alias_key', 'canonical_value', 'alias_value', 'expected'),
    [
        ('appium:noReset', 'noReset', False, True, {'appium:noReset': False}),
        ('appium:noReset', 'noReset', None, 'abc', {'appium:noReset': 'abc'}),
        ('appium:noReset', 'noReset', None, None, {}),
        ('appium:ms:c', 'ms:c', 'a', 'b', {'appium:ms:c': 'a'}),
        ('appium:ms:c', 'ms:c', 'a', None, {'appium:ms:c': 'a'}),
        ('appium:ms:c', 'ms:c', None, 'b', {'ms:c': 'b'}),
        ('appium:ms:c', 'ms:c', None, None, {}),
    ],
)
def test_load_capabilities_matches_as_w3c_canonical_precedence(
    canonical_key, alias_key, canonical_value, alias_value, expected
):
    canonical_first = (
        AppiumOptions()
        .load_capabilities({canonical_key: 'old'})
        .load_capabilities({canonical_key: canonical_value, alias_key: alias_value})
    )
    alias_first = (
        AppiumOptions()
        .load_capabilities({canonical_key: 'old'})
        .load_capabilities({alias_key: alias_value, canonical_key: canonical_value})
    )

    assert canonical_first.to_capabilities() == expected
    assert alias_first.to_capabilities() == expected


def test_as_w3c_converts_uncontested_aliases_and_keeps_distinct_keys():
    nested = {'args': ['-headless']}
    raw = {'platform': 'Android', 'automationName': 'UIAutomator2', 'moz:firefoxOptions': nested}
    always_match = AppiumOptions.as_w3c(raw)['capabilities']['alwaysMatch']
    nested['args'].append('--extra')

    assert always_match == {
        'platformName': 'Android',
        'appium:automationName': 'UIAutomator2',
        'moz:firefoxOptions': {'args': ['-headless']},
    }
