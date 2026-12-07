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

import warnings

import httpretty

from appium.webdriver.webelement import WebElement
from test.unit.helper.test_helper import android_w3c_driver, appium_command, get_httpretty_request_body


class TestWebDriverActionHelpers:
    @httpretty.activate
    def test_scroll_default_and_custom_duration(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/actions'),
            body='{"value": null}',
        )
        origin_el = WebElement(driver, 'el-origin')
        dest_el = WebElement(driver, 'el-dest')

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            returned = driver.scroll(origin_el, dest_el)

        assert returned is driver
        body = get_httpretty_request_body(httpretty.last_request())
        touch_actions = [entry for entry in body['actions'] if entry['id'] == 'touch'][0]['actions']
        assert touch_actions[0]['type'] == 'pointerMove'
        assert touch_actions[0]['origin'] == {'element-6066-11e4-a52e-4f735466cecf': 'el-origin'}
        assert touch_actions[1]['type'] == 'pointerDown'
        assert touch_actions[2]['type'] == 'pointerMove'
        assert touch_actions[2]['duration'] == 600
        assert touch_actions[2]['origin'] == {'element-6066-11e4-a52e-4f735466cecf': 'el-dest'}
        assert touch_actions[3]['type'] == 'pointerUp'

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            returned = driver.scroll(origin_el, dest_el, duration=1200)

        assert returned is driver
        body = get_httpretty_request_body(httpretty.last_request())
        touch_actions = [entry for entry in body['actions'] if entry['id'] == 'touch'][0]['actions']
        assert touch_actions[2]['duration'] == 1200

    @httpretty.activate
    def test_drag_and_drop_without_and_with_pause(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/actions'),
            body='{"value": null}',
        )
        origin_el = WebElement(driver, 'el-1')
        dest_el = WebElement(driver, 'el-2')

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            returned = driver.drag_and_drop(origin_el, dest_el)

        assert returned is driver
        body = get_httpretty_request_body(httpretty.last_request())
        mouse_actions = [entry for entry in body['actions'] if entry['id'] == 'mouse'][0]['actions']
        assert [a['type'] for a in mouse_actions] == ['pointerMove', 'pointerDown', 'pointerMove', 'pointerUp']
        assert mouse_actions[0]['origin'] == {'element-6066-11e4-a52e-4f735466cecf': 'el-1'}
        assert mouse_actions[2]['origin'] == {'element-6066-11e4-a52e-4f735466cecf': 'el-2'}

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            driver.drag_and_drop(origin_el, dest_el, pause=0.5)

        body = get_httpretty_request_body(httpretty.last_request())
        mouse_actions = [entry for entry in body['actions'] if entry['id'] == 'mouse'][0]['actions']
        assert [a['type'] for a in mouse_actions] == ['pointerMove', 'pointerDown', 'pause', 'pointerMove', 'pointerUp']
        assert mouse_actions[0]['origin'] == {'element-6066-11e4-a52e-4f735466cecf': 'el-1'}
        assert mouse_actions[2]['duration'] == 500
        assert mouse_actions[3]['origin'] == {'element-6066-11e4-a52e-4f735466cecf': 'el-2'}

    @httpretty.activate
    def test_tap_single_finger_default_and_custom_duration(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/actions'),
            body='{"value": null}',
        )

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            returned = driver.tap([(100, 200)])

        assert returned is driver
        body = get_httpretty_request_body(httpretty.last_request())
        touch_actions = [entry for entry in body['actions'] if entry['id'] == 'touch'][0]['actions']
        assert touch_actions[0]['x'] == 100
        assert touch_actions[0]['y'] == 200
        assert [a['type'] for a in touch_actions] == ['pointerMove', 'pointerDown', 'pause', 'pointerUp']
        assert touch_actions[2]['duration'] == 100

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            driver.tap([(50, 75)], duration=500)

        body = get_httpretty_request_body(httpretty.last_request())
        touch_actions = [entry for entry in body['actions'] if entry['id'] == 'touch'][0]['actions']
        assert touch_actions[2]['duration'] == 500

    @httpretty.activate
    def test_tap_multi_finger_default_and_custom_duration(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/actions'),
            body='{"value": null}',
        )

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            returned = driver.tap([(10, 20), (30, 40)])

        assert returned is driver
        body = get_httpretty_request_body(httpretty.last_request())
        assert [entry['id'] for entry in body['actions']] == ['finger1', 'finger2']
        assert body['actions'][0]['actions'][0]['x'] == 10
        assert body['actions'][0]['actions'][2]['duration'] == 100
        assert body['actions'][1]['actions'][0]['x'] == 30
        assert body['actions'][1]['actions'][2]['duration'] == 100

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            driver.tap([(10, 20), (30, 40)], duration=350)

        body = get_httpretty_request_body(httpretty.last_request())
        assert body['actions'][0]['actions'][2]['duration'] == 350
        assert body['actions'][1]['actions'][2]['duration'] == 350

    @httpretty.activate
    def test_swipe_zero_and_positive_duration(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/actions'),
            body='{"value": null}',
        )

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            returned = driver.swipe(10, 20, 100, 200)

        assert returned is driver
        body = get_httpretty_request_body(httpretty.last_request())
        touch_actions = [entry for entry in body['actions'] if entry['id'] == 'touch'][0]['actions']
        assert [(a['type'], a.get('x'), a.get('y')) for a in touch_actions] == [
            ('pointerMove', 10, 20),
            ('pointerDown', None, None),
            ('pointerMove', 100, 200),
            ('pointerUp', None, None),
        ]

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            driver.swipe(10, 20, 100, 200, duration=750)

        body = get_httpretty_request_body(httpretty.last_request())
        touch_actions = [entry for entry in body['actions'] if entry['id'] == 'touch'][0]['actions']
        assert touch_actions[2]['duration'] == 750

    @httpretty.activate
    def test_flick(self):
        driver = android_w3c_driver()
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/actions'),
            body='{"value": null}',
        )

        with warnings.catch_warnings():
            warnings.simplefilter('ignore', DeprecationWarning)
            returned = driver.flick(15, 25, 150, 250)

        assert returned is driver
        body = get_httpretty_request_body(httpretty.last_request())
        touch_actions = [entry for entry in body['actions'] if entry['id'] == 'touch'][0]['actions']
        assert [(a['type'], a.get('x'), a.get('y')) for a in touch_actions] == [
            ('pointerMove', 15, 25),
            ('pointerDown', None, None),
            ('pointerMove', 150, 250),
            ('pointerUp', None, None),
        ]
