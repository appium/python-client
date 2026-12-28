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


def test_load_capabilities_roundtrips_proxy_dict():
    proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example:8080'})
    options = UiAutomator2Options()
    options.proxy = proxy

    reloaded = UiAutomator2Options().load_capabilities(options.to_capabilities())
    assert reloaded.proxy is not None
    assert reloaded.proxy.proxy_type == ProxyType.MANUAL
    assert reloaded.proxy.http_proxy == 'proxy.example:8080'
    assert reloaded.proxy.to_capabilities() == proxy.to_capabilities()
    assert reloaded.to_w3c() == options.to_w3c()


def test_load_capabilities_handles_proxy_instance_replace_and_clear():
    proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example:8080'})
    options = UiAutomator2Options().load_capabilities({'proxy': proxy})

    assert options.proxy is proxy
    assert options.to_capabilities()['proxy'] == proxy.to_capabilities()
    assert json.loads(json.dumps(options.to_w3c()))['capabilities']['alwaysMatch']['proxy'] == proxy.to_capabilities()

    options.load_capabilities({'proxy': {'proxyType': 'direct'}})
    assert options.proxy is not None
    assert options.proxy.proxy_type == ProxyType.DIRECT
    assert options.to_capabilities()['proxy'] == {'proxyType': 'direct'}

    options.load_capabilities({'proxy': None})
    assert options.proxy is None
    assert 'proxy' not in options.to_capabilities()


def test_load_capabilities_preserves_previous_proxy_when_conversion_fails():
    class FailingProxy(Proxy):
        def to_capabilities(self):
            raise TypeError('no_proxy list must contain only strings')

    existing = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example:8080'})
    options = UiAutomator2Options()
    options.proxy = existing

    with pytest.raises(TypeError):
        options.load_capabilities({'proxy': FailingProxy()})

    assert options.proxy is existing
    assert options.to_capabilities()['proxy'] == existing.to_capabilities()


def test_load_capabilities_keeps_custom_and_prefixed_proxy_isolated():
    proxy = Proxy({'proxyType': ProxyType.MANUAL, 'httpProxy': 'proxy.example:8080'})
    options = UiAutomator2Options()
    options.proxy = proxy

    options.load_capabilities({'appium:proxy': {'proxyType': 'direct'}})
    assert options.proxy is proxy
    assert options.get_capability('appium:proxy') == {'proxyType': 'direct'}

    options.load_capabilities({'proxy': {'proxyType': 'custom'}})
    assert options.proxy is None
    assert options.to_w3c()['capabilities']['alwaysMatch']['proxy'] == {'proxyType': 'custom'}


def test_default_capabilities_are_unchanged():
    assert AppiumOptions().to_capabilities() == {}
    assert UiAutomator2Options().to_w3c() == {
        'capabilities': {
            'firstMatch': [{}],
            'alwaysMatch': {'appium:automationName': 'UIAutomator2', 'platformName': 'Android'},
        }
    }
