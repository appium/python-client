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

from appium.drivers.xcuitest import XCUITestOptions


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
