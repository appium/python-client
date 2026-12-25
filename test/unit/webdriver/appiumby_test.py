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
from selenium.webdriver.common.by import By

from appium.webdriver.common.appiumby import AppiumBy


class StandInBy(AppiumBy):
    pass


def test_core_has_only_cross_platform_strategies():
    own = {k for k in vars(AppiumBy) if k.isupper()}
    assert own == {'ACCESSIBILITY_ID'}
    assert AppiumBy.ACCESSIBILITY_ID == 'accessibility id'
    assert AppiumBy.XPATH == By.XPATH


def test_of_returns_the_given_strategy():
    assert AppiumBy.of('-my strategy') == '-my strategy'
    assert StandInBy.of('-custom') == '-custom'


@pytest.mark.parametrize('invalid', ['', '  ', None, 1])
def test_of_rejects_invalid_strategy(invalid):
    with pytest.raises(ValueError, match='non-empty string'):
        AppiumBy.of(invalid)
