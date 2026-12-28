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

import pytest
from selenium.common.exceptions import InvalidArgumentException
from selenium.webdriver.common.proxy import Proxy, ProxyType

from appium.options.android import UiAutomator2Options
from appium.options.common import AppiumOptions


def test_proxy_is_none_by_default():
    assert AppiumOptions().proxy is None
    assert UiAutomator2Options().proxy is None


def test_proxy_can_be_set():
    proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example:8080'})
    options = UiAutomator2Options()
    options.proxy = proxy

    assert options.proxy is proxy
    assert options.to_w3c()['capabilities']['alwaysMatch']['proxy'] == {
        'proxyType': 'manual',
        'httpProxy': 'proxy.example:8080',
    }


def test_proxy_can_be_cleared_and_rejects_invalid_values():
    proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example:8080'})
    options = UiAutomator2Options()
    options.proxy = proxy
    options.proxy = None

    assert options.proxy is None
    assert 'proxy' not in options.to_capabilities()
    assert 'proxy' not in options.to_w3c()['capabilities']['alwaysMatch']

    with pytest.raises(InvalidArgumentException):
        options.proxy = {'proxyType': 'manual'}  # type: ignore[assignment]


def test_proxy_roundtrips_through_load_capabilities():
    proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example:8080'})
    options = UiAutomator2Options()
    options.proxy = proxy

    reloaded = UiAutomator2Options().load_capabilities(options.to_capabilities())
    assert reloaded.proxy is not None
    assert reloaded.proxy.proxy_type == ProxyType.MANUAL
    assert reloaded.proxy.http_proxy == 'proxy.example:8080'
    assert reloaded.proxy.to_capabilities() == proxy.to_capabilities()


def test_set_capability_keeps_proxy_in_sync():
    proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example:8080'})
    options = UiAutomator2Options()
    options.proxy = proxy

    options.set_capability('proxy', None)
    assert options.proxy is None
    assert 'proxy' not in options.to_capabilities()

    options.proxy = proxy
    options.set_capability('proxy', {'proxyType': 'direct'})
    assert options.proxy is not None
    assert options.proxy.proxy_type == ProxyType.DIRECT
    assert options.proxy.to_capabilities() == {'proxyType': 'direct'}

    result = options.set_capability('proxy', proxy)
    assert result is options
    assert options.proxy is proxy
    assert options.to_capabilities()['proxy'] == proxy.to_capabilities()
    assert json.loads(json.dumps(options.to_w3c()))['capabilities']['alwaysMatch']['proxy'] == proxy.to_capabilities()


def test_appium_prefixed_proxy_and_custom_proxy_dict_stay_isolated():
    proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example:8080'})
    options = UiAutomator2Options()
    options.proxy = proxy
    options.set_capability('appium:proxy', {'proxyType': 'direct'})

    assert options.proxy is proxy
    assert options.get_capability('appium:proxy') == {'proxyType': 'direct'}

    custom = UiAutomator2Options().load_capabilities({'proxy': {'proxyType': 'custom'}})
    assert custom.to_w3c()['capabilities']['alwaysMatch']['proxy'] == {'proxyType': 'custom'}


def test_default_capabilities_are_unchanged():
    assert AppiumOptions().to_capabilities() == {}
    assert UiAutomator2Options().to_w3c() == {
        'capabilities': {
            'firstMatch': [{}],
            'alwaysMatch': {'appium:automationName': 'UIAutomator2', 'platformName': 'Android'},
        }
    }
