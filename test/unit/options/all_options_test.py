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
from appium.options.gecko import GeckoOptions
from appium.options.ios import SafariOptions, XCUITestOptions
from appium.options.mac import Mac2Options
from appium.options.windows import WincoreOptions, WindowsOptions


def _discover_options_classes() -> tuple[list[type[AppiumOptions]], list[tuple[type, str, str]]]:
    concrete_classes: list[type[AppiumOptions]] = []
    mixin_entries: list[tuple[type, str, str]] = []

    for modinfo in pkgutil.walk_packages(options_pkg.__path__, options_pkg.__name__ + '.'):
        module = importlib.import_module(modinfo.name)
        constants = {k: v for k, v in vars(module).items() if k.isupper() and isinstance(v, str)}
        for name, obj in inspect.getmembers(module, inspect.isclass):
            if obj.__module__ != modinfo.name or name.startswith('_'):
                continue
            if issubclass(obj, AppiumOptions):
                concrete_classes.append(obj)
            elif name.endswith(('Option', 'Options')):
                props = [k for k, v in obj.__dict__.items() if isinstance(v, property)]
                assert len(props) == 1, f'{modinfo.name}.{name} must expose exactly one property, got {props}'
                assert len(constants) == 1, f'{modinfo.name}.{name} must declare one capability constant, got {constants}'
                cap_name = next(iter(constants.values()))
                mixin_entries.append((obj, props[0], cap_name))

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
    assert len(OPTION_MIXIN_ENTRIES) >= 230
    # Verify every concrete options class inherits only tested option mixins
    discovered_mixins = {cls for cls, _, _ in OPTION_MIXIN_ENTRIES}
    for concrete_cls in CONCRETE_OPTIONS_CLASSES:
        for base in concrete_cls.__mro__:
            if base.__module__.startswith('appium.options.') and base.__name__.endswith('Option'):
                assert base in discovered_mixins, f'{base} missing from discovered mixins'


@pytest.mark.parametrize(
    'mixin_cls,prop_name,cap_name',
    OPTION_MIXIN_ENTRIES,
    ids=[f'{cls.__module__}.{cls.__name__}' for cls, _, _ in OPTION_MIXIN_ENTRIES],
)
def test_option_mixin_default_prefix_and_roundtrip(mixin_cls: type, prop_name: str, cap_name: str):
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

    expected_key = _expected_w3c_key(cap_name)
    caps = options.to_capabilities()
    assert expected_key in caps, f'Expected {expected_key!r} in {caps!r}'
    if expected_key != cap_name:
        assert cap_name not in caps

    w3c_always_match = options.to_w3c()['capabilities']['alwaysMatch']
    assert expected_key in w3c_always_match
    assert w3c_always_match[expected_key] == caps[expected_key]

    # Round-trip through load_capabilities into a fresh instance
    reloaded = _SingleOption().load_capabilities(caps)
    assert getattr(reloaded, prop_name) == sample
    assert reloaded.to_capabilities() == caps

    # Setting capability to None clears it back to default None
    options.set_capability(cap_name, None)
    assert getattr(options, prop_name) is None
    assert expected_key not in options.to_capabilities()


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
    for base in options_cls.__mro__:
        if base.__module__.startswith('appium.options.') and base.__name__.endswith('Option'):
            prop_name = next(k for k, v in base.__dict__.items() if isinstance(v, property))
            module = importlib.import_module(base.__module__)
            cap_name = next(v for k, v in vars(module).items() if k.isupper() and isinstance(v, str))
            if cap_name not in default_keys and _expected_w3c_key(cap_name) not in default_keys:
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

    # Float-second timedelta option
    xcui.wait_for_idle_timeout = 1.5
    assert xcui.wait_for_idle_timeout == timedelta(seconds=1.5)
    xcui.wait_for_idle_timeout = timedelta(milliseconds=500)
    assert xcui.to_capabilities()['appium:waitForIdleTimeout'] == 0.5

    # PathLike conversion on Mac2Options
    mac = Mac2Options()
    mac.app_path = Path('/Applications/Calculator.app')
    assert mac.app_path == str(Path('/Applications/Calculator.app'))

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
