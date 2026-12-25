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

"""Reflective checks of the option mixins and options classes of one package.

A test module passes its own options package, so neither the core nor the testkit names a driver:
parametrize `check_option` over `mixins` and `check_options_class` over `classes`.
"""

import importlib
import inspect
import pkgutil
import types
from datetime import timedelta
from typing import Any, Union, get_args, get_origin, get_type_hints

import appium.options as core_options
from appium.options.common.base import APPIUM_PREFIX, AppiumOptions

__all__ = ['OptionContract']

# Wire names of the core options which differ from appium:<lowerCamelCase property name>
_CORE_WIRE_KEYS = {'browser_name': 'browserName'}

# 32.3 seconds is 32.299999999999997 as a float, so a truncating conversion would lose a millisecond
_DURATION = timedelta(milliseconds=32300)

_SCALAR_SAMPLES: dict[Any, Any] = {bool: True, str: 'sample-value', int: 42, float: 2.5, timedelta: _DURATION}


def _sample_dict_value(annotation: Any) -> dict[Any, Any]:
    args = get_args(annotation)
    if len(args) != 2:  # noqa: PLR2004 - key and value types
        return {'key': 'value'}
    val_type = args[1]
    val_origin = get_origin(val_type)
    if val_origin is dict:
        return {'com.example.app': {'calendar': 'YES'}}
    if val_origin in (Union, types.UnionType):
        return {'key': ['val1', 'val2']}
    if val_type is timedelta:
        return {'default': _DURATION}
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


def _discover(package: types.ModuleType) -> tuple[list[type[AppiumOptions]], list[type]]:
    """The options classes and the option mixins defined in `package`"""
    classes: list[type[AppiumOptions]] = []
    mixins: list[type] = []
    for modinfo in pkgutil.walk_packages(package.__path__, package.__name__ + '.'):
        module = importlib.import_module(modinfo.name)
        for name, obj in inspect.getmembers(module, inspect.isclass):
            if obj.__module__ != modinfo.name or name.startswith('_'):
                continue
            if issubclass(obj, AppiumOptions):
                classes.append(obj)
            elif name.endswith(('Option', 'Options')):
                mixins.append(obj)
    return classes, mixins


def _property_name(mixin: type) -> str:
    props = [k for k, v in mixin.__dict__.items() if isinstance(v, property)]
    assert len(props) == 1, f'{mixin.__module__}.{mixin.__name__} must expose exactly one property, got {props}'
    return props[0]


def _wire_key(prop_name: str, prefix: str, exceptions: dict[str, str]) -> str:
    if prop_name in exceptions:
        return exceptions[prop_name]
    first, *rest = prop_name.split('_')
    return prefix + first + ''.join(word.capitalize() for word in rest)


def _w3c_key(cap_name: str) -> str:
    if cap_name in AppiumOptions.W3C_CAPABILITY_NAMES or ':' in cap_name:
        return cap_name
    return f'{APPIUM_PREFIX}{cap_name}'


class OptionContract:
    """The checks of the options in one package

    Args:
        package: The options package, e.g. `appium.options`
        prefix: The namespace of the package's capabilities
        wire_keys: The wire names which differ from `<prefix><lowerCamelCase property name>`
        overrides: (sample value, wire name) of each setter which an options class of the package defines itself
    """

    def __init__(
        self,
        package: types.ModuleType,
        prefix: str = APPIUM_PREFIX,
        wire_keys: dict[str, str] | None = None,
        overrides: dict[str, tuple[Any, str]] | None = None,
    ) -> None:
        self.classes, self.mixins = _discover(package)
        self._overrides = overrides or {}
        core_mixins = _discover(core_options)[1]
        self._wire_keys = {mixin: _wire_key(_property_name(mixin), APPIUM_PREFIX, _CORE_WIRE_KEYS) for mixin in core_mixins}
        self._wire_keys |= {
            mixin: _wire_key(_property_name(mixin), prefix, _CORE_WIRE_KEYS | (wire_keys or {})) for mixin in self.mixins
        }
        assert self.classes or self.mixins, f'No options found in {package.__name__}'

    def check_option(self, mixin: type) -> None:
        """Default, wire name, W3C form, round-trip and removal of one option"""
        prop_name, expected_wire_key = _property_name(mixin), self._wire_keys[mixin]

        class _SingleOption(AppiumOptions, mixin):  # type: ignore[misc,valid-type]
            pass

        options = _SingleOption()
        assert getattr(options, prop_name) is None

        prop = getattr(mixin, prop_name)
        assert prop.fset is not None
        param_name = list(inspect.signature(prop.fset).parameters.keys())[1]
        sample = _sample_value_for_annotation(get_type_hints(prop.fset)[param_name])

        setattr(options, prop_name, sample)
        assert getattr(options, prop_name) == sample

        caps = options.to_capabilities()
        assert expected_wire_key in caps, f'Expected {expected_wire_key!r} in {caps!r}'
        if expected_wire_key.startswith(APPIUM_PREFIX):
            assert expected_wire_key.removeprefix(APPIUM_PREFIX) not in caps
        assert options.to_w3c()['capabilities']['alwaysMatch'][expected_wire_key] == caps[expected_wire_key]

        reloaded = _SingleOption().load_capabilities(caps)
        assert getattr(reloaded, prop_name) == sample
        assert reloaded.to_capabilities() == caps

        options.set_capability(expected_wire_key, None)
        assert getattr(options, prop_name) is None
        assert expected_wire_key not in options.to_capabilities()

    def check_options_class(self, options_class: type[AppiumOptions]) -> None:
        """Default capabilities, unset options and own setters of one options class"""
        for base in options_class.__mro__:
            if base.__module__.startswith('appium.') and base.__name__.endswith('Option'):
                assert base in self._wire_keys, f'{base} is not a discovered option'

        options = options_class()
        defaults = options.default_capabilities
        caps = options.to_capabilities()
        assert caps == defaults

        # to_capabilities() must return a copy rather than the internal state
        caps['appium:mutatedKey'] = 'mutated'
        assert 'appium:mutatedKey' not in options.to_capabilities()

        always_match = options.to_w3c()['capabilities']['alwaysMatch']
        for key, value in defaults.items():
            assert always_match[_w3c_key(key)] == value

        default_keys = {_w3c_key(key) for key in defaults}
        for mixin, wire_key in self._wire_keys.items():
            if issubclass(options_class, mixin) and _w3c_key(wire_key) not in default_keys:
                assert getattr(options, _property_name(mixin)) is None

        reloaded = options_class().load_capabilities(always_match)
        assert reloaded.to_w3c() == options.to_w3c()

        self._check_overrides(options_class)

    def _check_overrides(self, options_class: type[AppiumOptions]) -> None:
        setters = {
            name
            for name, attr in options_class.__dict__.items()
            if isinstance(attr, property) and attr.fset is not None and name != 'default_capabilities'
        }
        assert setters == set(self._overrides), f'List every setter of {options_class.__name__} in `overrides`'
        for prop_name, (sample, wire_key) in self._overrides.items():
            options = options_class()
            assert getattr(options, prop_name) is None
            setattr(options, prop_name, sample)
            assert getattr(options, prop_name) == sample
            assert options.to_w3c()['capabilities']['alwaysMatch'][wire_key] == sample
            assert getattr(options_class().load_capabilities(options.to_capabilities()), prop_name) == sample
