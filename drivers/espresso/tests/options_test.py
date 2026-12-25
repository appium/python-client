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

import pytest

import appium.drivers.espresso.options as options_pkg
from appium.drivers.espresso import EspressoOptions
from appium_testkit.option_contract import OptionContract

CONTRACT = OptionContract(options_pkg, wire_keys={'auto_web_view': 'appium:autoWebview'})


@pytest.mark.parametrize('mixin', CONTRACT.mixins, ids=lambda cls: cls.__name__)
def test_option(mixin: type) -> None:
    CONTRACT.check_option(mixin)


@pytest.mark.parametrize('options_class', CONTRACT.classes, ids=lambda cls: cls.__name__)
def test_options_class(options_class: type) -> None:
    CONTRACT.check_options_class(options_class)


def test_espresso_build_config_is_a_json_string_or_a_path() -> None:
    options = EspressoOptions()
    options.espresso_build_config = {'toolsVersions': {'gradle': '8.0'}}
    assert options.to_capabilities()['appium:espressoBuildConfig'] == '{"toolsVersions": {"gradle": "8.0"}}'
    assert options.espresso_build_config == {'toolsVersions': {'gradle': '8.0'}}
    options.espresso_build_config = '/path/to/config.json'
    assert options.espresso_build_config == '/path/to/config.json'
