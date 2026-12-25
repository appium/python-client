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

import base64
import json

import httpretty
import pytest

from appium.options.common import AppiumOptions
from appium.plugins.images import ImagesBy, ImagesMixin, ImagesPlugin, ImagesSetting
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver
from appium_testkit.constants import SERVER_URL_BASE
from appium_testkit.mock_server import appium_command, generic_w3c_driver, get_httpretty_request_body


class TestImagesPlugin:
    @httpretty.activate
    def test_match_images_features_with_str_and_options(self):
        driver = ImagesPlugin(generic_w3c_driver())
        expected = {
            'count': 5,
            'totalCount': 10,
            'points1': [{'x': 1, 'y': 2}],
            'rect1': {'x': 0, 'y': 0, 'width': 10, 'height': 10},
            'points2': [{'x': 3, 'y': 4}],
            'rect2': {'x': 2, 'y': 2, 'width': 10, 'height': 10},
            'visualization': 'cG5n',
        }
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/appium/compare_images'),
            body=json.dumps({'value': expected}),
        )

        img1 = base64.b64encode(b'image-one').decode('ascii')
        img2 = base64.b64encode(b'image-two').decode('ascii')
        result = driver.match_images_features(
            img1,
            img2,
            visualize=True,
            detectorName='ORB',
            matchFunc='BruteForce',
            goodMatchesFactor=40,
        )

        assert result == expected
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'mode': 'matchFeatures',
            'firstImage': img1,
            'secondImage': img2,
            'options': {
                'visualize': True,
                'detectorName': 'ORB',
                'matchFunc': 'BruteForce',
                'goodMatchesFactor': 40,
            },
        }

    @httpretty.activate
    def test_match_images_features_accepts_bytes_payload(self):
        driver = ImagesPlugin(generic_w3c_driver())
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/appium/compare_images'),
            body=json.dumps({'value': {'count': 0, 'totalCount': 0}}),
        )

        img1 = base64.b64encode(b'first')
        img2 = base64.b64encode(b'second')
        result = driver.match_images_features(img1, img2)

        assert result == {'count': 0, 'totalCount': 0}
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'mode': 'matchFeatures',
            'firstImage': img1.decode('utf-8'),
            'secondImage': img2.decode('utf-8'),
            'options': {},
        }

    @httpretty.activate
    def test_find_image_occurrence_single_and_multiple(self):
        driver = ImagesPlugin(generic_w3c_driver())
        single_resp = {'rect': {'x': 10, 'y': 20, 'width': 30, 'height': 40}, 'score': 0.95}
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/appium/compare_images'),
            responses=[
                httpretty.Response(body=json.dumps({'value': single_resp})),
                httpretty.Response(body=json.dumps({'value': [single_resp, single_resp]})),
            ],
        )

        full_img = base64.b64encode(b'full-image').decode('ascii')
        part_img = base64.b64encode(b'partial-image')

        result_single = driver.find_image_occurrence(full_img, part_img, visualize=False)
        assert result_single == single_resp
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'mode': 'matchTemplate',
            'firstImage': full_img,
            'secondImage': part_img.decode('utf-8'),
            'options': {'visualize': False},
        }

        result_multi = driver.find_image_occurrence(full_img, part_img, multiple=True, threshold=0.8)
        assert result_multi == [single_resp, single_resp]
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'mode': 'matchTemplate',
            'firstImage': full_img,
            'secondImage': part_img.decode('utf-8'),
            'options': {'multiple': True, 'threshold': 0.8},
        }

    @httpretty.activate
    def test_get_images_similarity(self):
        driver = ImagesPlugin(generic_w3c_driver())
        expected = {'score': 0.99, 'visualization': 'dmFsaWQ='}
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/appium/compare_images'),
            body=json.dumps({'value': expected}),
        )

        img1 = base64.b64encode(b'a')
        img2 = base64.b64encode(b'b').decode('ascii')
        result = driver.get_images_similarity(img1, img2, visualize=True)

        assert result == expected
        assert get_httpretty_request_body(httpretty.last_request()) == {
            'mode': 'getSimilarity',
            'firstImage': img1.decode('utf-8'),
            'secondImage': img2,
            'options': {'visualize': True},
        }

    @httpretty.activate
    def test_invalid_non_utf8_bytes_raises_value_error(self):
        driver = ImagesPlugin(generic_w3c_driver())
        with pytest.raises(ValueError, match='base64-encode'):
            driver.get_images_similarity(b'\xff\xfe\xfd', 'YWJj')


class TestImagesPluginWiring:
    @httpretty.activate
    def test_plugin_keeps_the_exact_driver(self):
        wrapped = generic_w3c_driver()
        plugin = ImagesPlugin(wrapped)

        assert plugin.driver is wrapped

    @httpretty.activate
    def test_registering_twice_is_fine(self):
        wrapped = generic_w3c_driver()
        ImagesPlugin(wrapped)
        ImagesPlugin(wrapped)

    @httpretty.activate
    def test_commands_stay_local_to_the_wrapped_driver(self):
        first = generic_w3c_driver()
        second = generic_w3c_driver()
        ImagesPlugin(first)

        assert first.command_executor.get_command('compareImages') is not None
        assert second.command_executor.get_command('compareImages') is None

    @httpretty.activate
    def test_mixin_on_a_custom_driver_class(self):
        class MyDriver(WebDriver, ImagesMixin):
            pass

        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session'),
            body=json.dumps({'sessionId': '1234567890', 'capabilities': {'platformName': 'Android'}}),
        )
        driver = MyDriver(SERVER_URL_BASE, options=AppiumOptions())
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/appium/compare_images'),
            body=json.dumps({'value': {'score': 1.0}}),
        )

        assert driver.get_images_similarity('YQ==', 'Yg==') == {'score': 1.0}

    def test_core_driver_has_no_image_comparison(self):
        assert not hasattr(WebDriver, 'get_images_similarity')

    def test_locator_and_settings_constants(self):
        assert issubclass(ImagesBy, AppiumBy)
        assert ImagesBy.IMAGE == '-image'
        assert ImagesSetting.IMAGE_MATCH_THRESHOLD == 'imageMatchThreshold'
