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

from appium.options.common.base import AppiumOptions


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
