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

from pathlib import Path

import pytest

import appium.drivers.mac2.options as options_pkg
from appium.drivers.mac2 import Mac2Options
from appium_testkit.option_contract import OptionContract

CONTRACT = OptionContract(
    options_pkg,
    overrides={
        'prerun': ({'script': 'return 1'}, 'appium:prerun'),
        'postrun': ({'command': 'echo done'}, 'appium:postrun'),
        'system_port': (10101, 'appium:systemPort'),
        'system_host': ('0.0.0.0', 'appium:systemHost'),
        'bundle_id': ('com.apple.TextEdit', 'appium:bundleId'),
    },
)


@pytest.mark.parametrize('mixin', CONTRACT.mixins, ids=lambda cls: cls.__name__)
def test_option(mixin: type) -> None:
    CONTRACT.check_option(mixin)


@pytest.mark.parametrize('options_class', CONTRACT.classes, ids=lambda cls: cls.__name__)
def test_options_class(options_class: type) -> None:
    CONTRACT.check_options_class(options_class)


def test_app_path_accepts_a_path_object() -> None:
    options = Mac2Options()
    options.app_path = Path('/Applications/Calculator.app')
    assert options.app_path == str(Path('/Applications/Calculator.app'))
