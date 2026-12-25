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

import json
from datetime import datetime, timedelta, timezone

import httpretty
import pytest

from appium.options.common import AppiumOptions
from appium.plugins.detox_xcuitest import (
    DetoxBy,
    DetoxConfig,
    DetoxContext,
    DetoxOption,
    DetoxXcuitestMixin,
    DetoxXcuitestPlugin,
)
from appium.webdriver.webdriver import WebDriver
from appium.webdriver.webelement import WebElement
from appium_testkit.mock_server import appium_command, generic_w3c_driver, mock_session
from appium_testkit.wire import assert_last_wire

SCRIPT = '/session/$sessionId/execute/sync'
W3C_ELEMENT = 'element-6066-11e4-a52e-4f735466cecf'
REF = {W3C_ELEMENT: 'el-1'}


def _register(path: str, value=None) -> None:
    httpretty.register_uri(httpretty.POST, appium_command(f'/session/1234567890{path}'), body=json.dumps({'value': value}))


def _detox() -> DetoxXcuitestPlugin:
    return DetoxXcuitestPlugin(generic_w3c_driver())


class TestDetoxOptions:
    def test_capability(self):
        class DetoxCapsOptions(AppiumOptions, DetoxOption):
            pass

        options = DetoxCapsOptions()
        assert options.detox is None

        options.detox = True
        assert options.to_capabilities()['appium:detox'] is True

        options.detox = DetoxConfig(connect_timeout=60000, port=0)
        assert options.detox == {'connectTimeout': 60000, 'port': 0}

        options.detox = {'connectTimeout': 1}
        assert options.detox == {'connectTimeout': 1}

        for off in (None, False):
            options.detox = True
            options.detox = off
            assert 'appium:detox' not in options.to_capabilities()

    def test_sync_settings_are_nested(self):
        config = DetoxConfig(max_timer_wait=0, blacklist_urls=['.*ads.*'], sync_disabled=False)
        assert config.to_dict() == {'syncSettings': {'maxTimerWait': 0, 'blacklistURLs': ['.*ads.*'], 'disabled': False}}
        assert DetoxConfig().to_dict() == {}


class TestDetoxXcuitestPlugin:
    @pytest.mark.parametrize(
        ('method', 'args', 'kwargs', 'script', 'expected'),
        [
            ('detox_swipe', ('el-1', 'left'), {}, 'Swipe', {'direction': 'left'}),
            (
                'detox_swipe',
                ('el-1', 'up'),
                {'speed': 'slow', 'offset': 0.5, 'start_x': 0, 'start_y': 1},
                'Swipe',
                {'direction': 'up', 'speed': 'slow', 'offset': 0.5, 'startX': 0, 'startY': 1},
            ),
            ('detox_scroll', ('el-1', 300), {}, 'Scroll', {'pixels': 300}),
            ('detox_scroll', ('el-1', 0, 'up'), {'start_x': 0.5}, 'Scroll', {'pixels': 0, 'direction': 'up', 'startX': 0.5}),
            ('detox_scroll_to', ('el-1', 'top'), {'start_y': 0.2}, 'ScrollTo', {'edge': 'top', 'startY': 0.2}),
            ('detox_tap', ('el-1', 0, 5), {}, 'Tap', {'x': 0, 'y': 5}),
            ('detox_multi_tap', ('el-1', 2), {}, 'MultiTap', {'times': 2}),
            ('detox_long_press', ('el-1',), {}, 'LongPress', {}),
            (
                'detox_long_press',
                ('el-1',),
                {'duration': 1500, 'x': 1, 'y': 2},
                'LongPress',
                {'duration': 1500, 'x': 1, 'y': 2},
            ),
            ('detox_pinch', ('el-1', 0.5), {'speed': 'slow'}, 'Pinch', {'scale': 0.5, 'speed': 'slow'}),
            (
                'detox_pinch_with_angle',
                ('el-1', 'inward'),
                {'angle': 1.5},
                'PinchWithAngle',
                {'direction': 'inward', 'angle': 1.5},
            ),
            ('detox_tap_key', ('el-1', 'return'), {}, 'TapKey', {'key': 'return'}),
            ('detox_replace_text', ('el-1', ''), {}, 'ReplaceText', {'text': ''}),
            ('detox_adjust_slider', ('el-1', 0), {}, 'AdjustSlider', {'position': 0}),
            ('detox_set_picker_column', ('el-1', 0, '100'), {}, 'SetPickerColumn', {'column': 0, 'value': '100'}),
            (
                'detox_set_date_picker',
                ('el-1', '2026-12-24T09:30:00Z'),
                {},
                'SetDatePicker',
                {'date': '2026-12-24T09:30:00Z'},
            ),
        ],
    )
    @httpretty.activate
    def test_gestures(self, method, args, kwargs, script, expected):
        detox = _detox()
        _register('/execute/sync')

        getattr(detox, method)(*args, **kwargs)

        wire_args = {'elementId': 'el-1', **expected}
        assert_last_wire('POST', SCRIPT, {'script': f'mobile: detox{script}', 'args': [wire_args]})

    @httpretty.activate
    def test_elements_are_sent_as_w3c_references(self):
        driver = generic_w3c_driver()
        _register('/execute/sync')

        DetoxXcuitestPlugin(driver).detox_long_press_and_drag(
            WebElement(driver, 'el-1'),
            WebElement(driver, 'el-2'),
            1000,
            start_x=0.1,
            start_y=0.2,
            end_x=0.3,
            end_y=0.4,
            speed='slow',
            hold_duration=0,
        )

        assert_last_wire(
            'POST',
            SCRIPT,
            {
                'script': 'mobile: detoxLongPressAndDrag',
                'args': [
                    {
                        'elementId': REF,
                        'targetElementId': {W3C_ELEMENT: 'el-2'},
                        'duration': 1000,
                        'startX': 0.1,
                        'startY': 0.2,
                        'endX': 0.3,
                        'endY': 0.4,
                        'speed': 'slow',
                        'holdDuration': 0,
                    }
                ],
            },
        )

    @httpretty.activate
    def test_date_from_datetime(self):
        detox = _detox()
        _register('/execute/sync')

        detox.detox_set_date_picker('el-1', datetime(2026, 12, 24, 9, 30, 15, 123456, tzinfo=timezone(timedelta(hours=2))))

        assert_last_wire(
            'POST',
            SCRIPT,
            {
                'script': 'mobile: detoxSetDatePicker',
                'args': [{'elementId': 'el-1', 'date': '2026-12-24T09:30:15+02:00'}],
            },
        )

    @httpretty.activate
    def test_date_without_timezone_is_refused(self):
        with pytest.raises(ValueError, match='timezone-aware'):
            _detox().detox_set_date_picker('el-1', datetime(2026, 12, 24, 9, 30))

    @httpretty.activate
    def test_status_and_reload(self):
        detox = _detox()
        _register('/execute/sync', {'app_status': 'idle'})

        assert detox.detox_status() == {'app_status': 'idle'}
        assert_last_wire('POST', SCRIPT, {'script': 'mobile: detoxStatus', 'args': [{}]})

        detox.detox_reload_react_native()
        assert_last_wire('POST', SCRIPT, {'script': 'mobile: detoxReloadReactNative', 'args': [{}]})

    @httpretty.activate
    def test_predicate_and_context_are_sent_as_they_are(self):
        driver = generic_w3c_driver()
        _register('/context')
        _register('/element', REF)

        driver.switch_to.context(DetoxContext.DETOX)
        assert_last_wire('POST', '/session/$sessionId/context', {'name': 'DETOX'})

        driver.find_element(DetoxBy.PREDICATE, "label == 'Save'")
        assert_last_wire('POST', '/session/$sessionId/element', {'using': '-detox predicate', 'value': "label == 'Save'"})

    @httpretty.activate
    def test_mixin(self):
        class DetoxDriver(WebDriver, DetoxXcuitestMixin):
            pass

        driver = mock_session(DetoxDriver, options=AppiumOptions().set_capability('appium:detox', True))
        _register('/execute/sync')

        driver.detox_multi_tap('el-1', 3)

        assert_last_wire('POST', SCRIPT, {'script': 'mobile: detoxMultiTap', 'args': [{'elementId': 'el-1', 'times': 3}]})
