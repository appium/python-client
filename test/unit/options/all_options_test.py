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

import importlib
import inspect
import pkgutil
import types
from datetime import timedelta
from pathlib import Path
from typing import Any, Union, get_args, get_origin, get_type_hints

import pytest

import appium.options as options_pkg
from appium.options.android import EspressoOptions
from appium.options.common.base import APPIUM_PREFIX, AppiumOptions
from appium.options.common.supports_capabilities import timedelta_to_ms
from appium.options.gecko import GeckoOptions
from appium.options.ios import SafariOptions, XCUITestOptions
from appium.options.mac import Mac2Options
from appium.options.windows import WincoreOptions, WindowsOptions

# Most capabilities use appium:<lowerCamelCase property name>. Keep only the
# wire names whose spelling or namespace differs from that convention.
_WIRE_KEY_EXCEPTIONS = {
    'auto_web_view': 'appium:autoWebview',
    'browser_name': 'browserName',
    'custom_ssl_cert': 'appium:customSSLCert',
    'device_udid': 'safari:deviceUDID',
    'experimental_webdriver': 'ms:experimental-webdriver',
    'firefox_options': 'moz:firefoxOptions',
    'force_quit': 'ms:forcequit',
    'launch_with_idb': 'appium:launchWithIDB',
    'prebuilt_wda_path': 'appium:prebuiltWDAPath',
    'show_ios_log': 'appium:showIOSLog',
    'updated_wda_bundle_id': 'appium:updatedWDABundleId',
    'use_json_source': 'appium:useJSONSource',
    'use_new_wda': 'appium:useNewWDA',
    'use_prebuilt_wda': 'appium:usePrebuiltWDA',
    'use_preinstalled_wda': 'appium:usePreinstalledWDA',
    'wait_for_app_launch': 'ms:waitForAppLaunch',
    'webkit_webrtc': 'webkit:WebRTC',
}


def _expected_wire_key(mixin: type, prop_name: str) -> str:
    if prop_name in _WIRE_KEY_EXCEPTIONS:
        return _WIRE_KEY_EXCEPTIONS[prop_name]
    first, *rest = prop_name.split('_')
    name = first + ''.join(word.capitalize() for word in rest)
    prefix = 'safari:' if mixin.__module__.startswith('appium.options.ios.safari.') else 'appium:'
    return prefix + name


# Overridden property setters defined directly on concrete AppiumOptions subclasses.
CONCRETE_OVERRIDDEN_SETTERS: list[tuple[type[AppiumOptions], str, Any, str]] = [
    (GeckoOptions, 'system_port', 4444, 'appium:systemPort'),
    (Mac2Options, 'prerun', {'script': 'return 1'}, 'appium:prerun'),
    (Mac2Options, 'postrun', {'command': 'echo done'}, 'appium:postrun'),
    (Mac2Options, 'system_port', 10101, 'appium:systemPort'),
    (Mac2Options, 'system_host', '0.0.0.0', 'appium:systemHost'),
    (Mac2Options, 'bundle_id', 'com.apple.TextEdit', 'appium:bundleId'),
    (WincoreOptions, 'app_top_level_window', '0x001A0B2C', 'appium:appTopLevelWindow'),
    (WindowsOptions, 'app', 'Root', 'appium:app'),
    (WindowsOptions, 'prerun', {'script': 'Write-Output 1'}, 'appium:prerun'),
    (WindowsOptions, 'postrun', {'command': 'Write-Output 2'}, 'appium:postrun'),
    (WindowsOptions, 'system_port', 5556, 'appium:systemPort'),
]


def _discover_options_classes() -> tuple[list[type[AppiumOptions]], list[tuple[type, str, str]]]:
    concrete_classes: list[type[AppiumOptions]] = []
    mixin_entries: list[tuple[type, str, str]] = []

    for modinfo in pkgutil.walk_packages(options_pkg.__path__, options_pkg.__name__ + '.'):
        module = importlib.import_module(modinfo.name)
        for name, obj in inspect.getmembers(module, inspect.isclass):
            if obj.__module__ != modinfo.name or name.startswith('_'):
                continue
            if issubclass(obj, AppiumOptions):
                concrete_classes.append(obj)
            elif name.endswith(('Option', 'Options')):
                props = [k for k, v in obj.__dict__.items() if isinstance(v, property)]
                assert len(props) == 1, f'{modinfo.name}.{name} must expose exactly one property, got {props}'
                prop_name = props[0]
                mixin_entries.append((obj, prop_name, _expected_wire_key(obj, prop_name)))

    return concrete_classes, mixin_entries


CONCRETE_OPTIONS_CLASSES, OPTION_MIXIN_ENTRIES = _discover_options_classes()


def _expected_w3c_key(cap_name: str) -> str:
    if cap_name in AppiumOptions.W3C_CAPABILITY_NAMES or ':' in cap_name:
        return cap_name
    return f'{APPIUM_PREFIX}{cap_name}'


_SCALAR_SAMPLES: dict[Any, Any] = {
    bool: True,
    str: 'sample-value',
    int: 42,
    float: 2.5,
    timedelta: timedelta(seconds=5),
}


def _sample_dict_value(annotation: Any) -> dict[Any, Any]:
    args = get_args(annotation)
    if len(args) != 2:
        return {'key': 'value'}
    val_type = args[1]
    val_origin = get_origin(val_type)
    if val_origin is dict:
        return {'com.example.app': {'calendar': 'YES'}}
    if val_origin in (Union, types.UnionType):
        return {'key': ['val1', 'val2']}
    if val_type is timedelta:
        return {'default': timedelta(seconds=5)}
    if val_type is str:
        return {'key': 'value'}
    return {'key': 'value', 'count': 1}


def _sample_value_for_annotation(annotation: Any) -> Any:
    origin = get_origin(annotation)
    if origin in (Union, types.UnionType):
        members = [arg for arg in get_args(annotation) if arg is not type(None)]
        # Prefer concrete scalar/timedelta types first so round-trips are exact
        for preferred in (timedelta, bool, int, float, str):
            if preferred in members:
                return _SCALAR_SAMPLES[preferred]
        return _sample_value_for_annotation(members[0])

    if annotation in _SCALAR_SAMPLES:
        return _SCALAR_SAMPLES[annotation]
    if annotation is dict or origin is dict:
        return _sample_dict_value(annotation)
    if annotation is list or origin is list:
        args = get_args(annotation)
        return [8100, 8101] if args and args[0] is int else ['item1', 'item2']

    raise AssertionError(f'Unhandled option type annotation: {annotation!r}')


def test_all_public_options_classes_are_discovered():
    assert len(CONCRETE_OPTIONS_CLASSES) >= 10
    assert len(OPTION_MIXIN_ENTRIES) >= 245

    # Verify every concrete options class inherits only tested option mixins
    discovered_mixins = {cls for cls, _, _ in OPTION_MIXIN_ENTRIES}
    for concrete_cls in CONCRETE_OPTIONS_CLASSES:
        for base in concrete_cls.__mro__:
            if base.__module__.startswith('appium.options.') and base.__name__.endswith('Option'):
                assert base in discovered_mixins, f'{base} missing from discovered mixins'

    # Verify every concrete subclass overridden property setter is explicitly tested
    tested_overrides = {(cls, prop_name) for cls, prop_name, _, _ in CONCRETE_OVERRIDDEN_SETTERS}
    actual_overrides = {
        (concrete_cls, prop_name)
        for concrete_cls in CONCRETE_OPTIONS_CLASSES
        for prop_name, attr in concrete_cls.__dict__.items()
        if isinstance(attr, property)
        and prop_name != 'default_capabilities'
        and (concrete_cls, prop_name) != (AppiumOptions, 'proxy')
        and attr.fset is not None
    }
    assert actual_overrides == tested_overrides


@pytest.mark.parametrize(
    'mixin_cls,prop_name,expected_wire_key',
    OPTION_MIXIN_ENTRIES,
    ids=[f'{cls.__module__}.{cls.__name__}' for cls, _, _ in OPTION_MIXIN_ENTRIES],
)
def test_option_mixin_default_prefix_and_roundtrip(mixin_cls: type, prop_name: str, expected_wire_key: str):
    class _SingleOption(AppiumOptions, mixin_cls):  # type: ignore[misc,valid-type]
        pass

    options = _SingleOption()
    # Unset option defaults to None
    assert getattr(options, prop_name) is None

    prop = getattr(mixin_cls, prop_name)
    assert isinstance(prop, property)
    assert prop.fset is not None

    hints = get_type_hints(prop.fset)
    param_name = list(inspect.signature(prop.fset).parameters.keys())[1]
    sample = _sample_value_for_annotation(hints[param_name])

    setattr(options, prop_name, sample)
    assert getattr(options, prop_name) == sample

    caps = options.to_capabilities()
    assert expected_wire_key in caps, f'Expected {expected_wire_key!r} in {caps!r}'
    unprefixed = expected_wire_key.removeprefix(APPIUM_PREFIX)
    if expected_wire_key.startswith(APPIUM_PREFIX):
        assert unprefixed not in caps

    w3c_always_match = options.to_w3c()['capabilities']['alwaysMatch']
    assert expected_wire_key in w3c_always_match
    assert w3c_always_match[expected_wire_key] == caps[expected_wire_key]

    # Round-trip through load_capabilities into a fresh instance
    reloaded = _SingleOption().load_capabilities(caps)
    assert getattr(reloaded, prop_name) == sample
    assert reloaded.to_capabilities() == caps

    # Setting the property to None clears the capability back to default None
    setattr(options, prop_name, None)
    assert getattr(options, prop_name) is None
    assert expected_wire_key not in options.to_capabilities()
    assert expected_wire_key not in options.to_w3c()['capabilities']['alwaysMatch']

    # Setting capability to None clears it back to default None
    setattr(options, prop_name, sample)
    options.set_capability(expected_wire_key, None)
    assert getattr(options, prop_name) is None
    assert expected_wire_key not in options.to_capabilities()


def _setter_accepts_timedelta(mixin_cls: type, prop_name: str) -> bool:
    fset = getattr(mixin_cls, prop_name).fset
    param_name = list(inspect.signature(fset).parameters.keys())[1]
    annotation = get_type_hints(fset)[param_name]
    members = get_args(annotation) if get_origin(annotation) in (Union, types.UnionType) else (annotation,)
    return timedelta in members


TIMEDELTA_OPTION_ENTRIES = [
    (cls, prop_name) for cls, prop_name, _ in OPTION_MIXIN_ENTRIES if _setter_accepts_timedelta(cls, prop_name)
]


@pytest.mark.parametrize(
    'mixin_cls,prop_name',
    TIMEDELTA_OPTION_ENTRIES,
    ids=[f'{cls.__module__}.{cls.__name__}' for cls, _ in TIMEDELTA_OPTION_ENTRIES],
)
def test_option_mixin_keeps_the_milliseconds_of_a_timedelta(mixin_cls: type, prop_name: str):
    class _SingleOption(AppiumOptions, mixin_cls):  # type: ignore[misc,valid-type]
        pass

    # 32.3 seconds is 32.299999999999997 as a float, so int(total_seconds() * 1000) gives 32299
    value = timedelta(milliseconds=32300)
    options = _SingleOption()
    setattr(options, prop_name, value)
    assert getattr(options, prop_name) == value
    assert getattr(_SingleOption().load_capabilities(options.to_capabilities()), prop_name) == value


def test_command_timeouts_keeps_the_milliseconds_of_each_timedelta_of_a_dict():
    # The scalar form is covered above; the dict form converts each value on its own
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


def test_timedelta_to_ms_rounds_to_the_nearest_millisecond():
    assert timedelta_to_ms(timedelta(milliseconds=32300)) == 32300
    assert timedelta_to_ms(timedelta(seconds=1, microseconds=600)) == 1001
    assert timedelta_to_ms(timedelta(microseconds=400)) == 0


@pytest.mark.parametrize(
    'options_cls,prop_name,sample_value,expected_wire_key',
    CONCRETE_OVERRIDDEN_SETTERS,
    ids=[f'{cls.__name__}.{prop}' for cls, prop, _, _ in CONCRETE_OVERRIDDEN_SETTERS],
)
def test_concrete_options_overridden_setters(
    options_cls: type[AppiumOptions],
    prop_name: str,
    sample_value: Any,
    expected_wire_key: str,
):
    options = options_cls()
    assert getattr(options, prop_name) is None

    setattr(options, prop_name, sample_value)
    assert getattr(options, prop_name) == sample_value
    assert options.to_w3c()['capabilities']['alwaysMatch'][expected_wire_key] == sample_value

    reloaded = options_cls().load_capabilities(options.to_capabilities())
    assert getattr(reloaded, prop_name) == sample_value

    setattr(options, prop_name, None)
    assert getattr(options, prop_name) is None
    assert expected_wire_key not in options.to_capabilities()


@pytest.mark.parametrize(
    'options_cls',
    CONCRETE_OPTIONS_CLASSES,
    ids=[f'{cls.__module__}.{cls.__name__}' for cls in CONCRETE_OPTIONS_CLASSES],
)
def test_concrete_options_defaults_w3c_prefix_and_roundtrip(options_cls: type[AppiumOptions]):
    options = options_cls()
    defaults = options.default_capabilities
    caps = options.to_capabilities()
    assert caps == defaults

    # to_capabilities() must return a shallow copy rather than internal state
    caps['appium:mutatedKey'] = 'mutated'
    assert 'appium:mutatedKey' not in options.to_capabilities()

    always_match = options.to_w3c()['capabilities']['alwaysMatch']
    for key, value in defaults.items():
        expected_key = _expected_w3c_key(key)
        assert always_match[expected_key] == value

    # All unset option properties on the concrete class default to None
    default_keys = set(defaults.keys()) | {_expected_w3c_key(k) for k in defaults}
    for mixin, prop_name, wire_key in OPTION_MIXIN_ENTRIES:
        if (
            issubclass(options_cls, mixin)
            and wire_key not in default_keys
            and wire_key.removeprefix(APPIUM_PREFIX) not in default_keys
        ):
            assert getattr(options, prop_name) is None

    # Round-trip via load_capabilities
    reloaded = options_cls().load_capabilities(options.to_w3c()['capabilities']['alwaysMatch'])
    assert reloaded.to_w3c() == options.to_w3c()


def test_special_option_conversions_and_vendor_prefixes():
    # JSON-serialized dict and raw string fallback (EspressoBuildConfigOption)
    espresso = EspressoOptions()
    espresso.espresso_build_config = {'toolsVersions': {'gradle': '8.0'}}
    assert espresso.to_capabilities()['appium:espressoBuildConfig'] == '{"toolsVersions": {"gradle": "8.0"}}'
    assert espresso.espresso_build_config == {'toolsVersions': {'gradle': '8.0'}}
    espresso.espresso_build_config = '/path/to/config.json'
    assert espresso.espresso_build_config == '/path/to/config.json'
    espresso.espresso_build_config = None
    assert espresso.espresso_build_config is None
    assert 'appium:espressoBuildConfig' not in espresso.to_capabilities()

    # CommandTimeoutsOption supports dict[str, timedelta], timedelta, and int
    xcui = XCUITestOptions()
    xcui.command_timeouts = {'default': timedelta(seconds=2), 'findElement': timedelta(milliseconds=1500)}
    assert xcui.to_capabilities()['appium:commandTimeouts'] == {'default': 2000, 'findElement': 1500}
    assert xcui.command_timeouts == {'default': timedelta(seconds=2), 'findElement': timedelta(milliseconds=1500)}
    xcui.command_timeouts = timedelta(seconds=3)
    assert xcui.to_capabilities()['appium:commandTimeouts'] == '3000'
    assert xcui.command_timeouts == timedelta(seconds=3)
    xcui.command_timeouts = 2500
    assert xcui.command_timeouts == timedelta(milliseconds=2500)

    # PermissionsOption serializes nested dict as JSON
    xcui.permissions = {'com.apple.mobilecal': {'calendar': 'YES'}}
    assert xcui.to_capabilities()['appium:permissions'] == '{"com.apple.mobilecal": {"calendar": "YES"}}'
    assert xcui.permissions == {'com.apple.mobilecal': {'calendar': 'YES'}}
    xcui.permissions = None
    assert xcui.permissions is None
    assert 'appium:permissions' not in xcui.to_capabilities()

    # Float-second timedelta option
    xcui.wait_for_idle_timeout = 1.5
    assert xcui.wait_for_idle_timeout == timedelta(seconds=1.5)
    xcui.wait_for_idle_timeout = timedelta(milliseconds=500)
    assert xcui.to_capabilities()['appium:waitForIdleTimeout'] == 0.5

    # PathLike conversion on Mac2Options
    mac = Mac2Options()
    mac.app_path = Path('/Applications/Calculator.app')
    assert mac.app_path == str(Path('/Applications/Calculator.app'))
    mac.app_path = None
    assert mac.app_path is None
    assert 'appium:appPath' not in mac.to_capabilities()

    # Vendor-prefixed capabilities must not receive an extra appium: prefix
    gecko = GeckoOptions()
    gecko.firefox_options = {'args': ['-headless']}
    assert 'moz:firefoxOptions' in gecko.to_w3c()['capabilities']['alwaysMatch']
    assert 'appium:moz:firefoxOptions' not in gecko.to_w3c()['capabilities']['alwaysMatch']

    safari = SafariOptions()
    safari.use_simulator = True
    assert safari.to_w3c()['capabilities']['alwaysMatch']['safari:useSimulator'] is True
    assert 'appium:safari:useSimulator' not in safari.to_w3c()['capabilities']['alwaysMatch']

    win = WindowsOptions()
    win.wait_for_app_launch = timedelta(seconds=12)
    assert win.to_w3c()['capabilities']['alwaysMatch']['ms:waitForAppLaunch'] == 12
    assert win.wait_for_app_launch == timedelta(seconds=12)

    wincore = WincoreOptions()
    wincore.browser_name = 'edge'
    assert wincore.to_w3c()['capabilities']['alwaysMatch']['browserName'] == 'edge'
    assert 'appium:browserName' not in wincore.to_w3c()['capabilities']['alwaysMatch']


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
    assert options.to_capabilities()[wire_key] == (timedelta_to_ms(value) if isinstance(value, timedelta) else value)
