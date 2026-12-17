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
from types import MappingProxyType

import httpretty
import pytest

from appium.options.common import AppiumOptions
from appium.plugins.flutter import (
    FlutterConfig,
    FlutterContext,
    FlutterFinder,
    FlutterMixin,
    FlutterOption,
    FlutterPlugin,
    flutter_element,
)
from appium.webdriver.webdriver import WebDriver
from appium.webdriver.webelement import WebElement
from appium_testkit.mock_server import appium_command, generic_w3c_driver, mock_session
from appium_testkit.wire import assert_last_wire

SCRIPT = '/session/$sessionId/execute/sync'
W3C_ELEMENT = 'element-6066-11e4-a52e-4f735466cecf'


def _decode(finder: str) -> dict:
    return json.loads(base64.b64decode(finder))


def _register(value=None) -> None:
    httpretty.register_uri(
        httpretty.POST, appium_command('/session/1234567890/execute/sync'), body=json.dumps({'value': value})
    )


def _flutter() -> FlutterPlugin:
    return FlutterPlugin(generic_w3c_driver())


class TestFlutterFinder:
    def test_by_value_key(self):
        finder = FlutterFinder()
        assert _decode(finder.by_value_key('increment')) == {
            'finderType': 'ByValueKey',
            'keyValueString': 'increment',
            'keyValueType': 'String',
        }
        assert _decode(finder.by_value_key(3))['keyValueType'] == 'int'

    def test_ids_are_compact_base64(self):
        assert FlutterFinder().by_text('Add') == base64.b64encode(b'{"finderType":"ByText","text":"Add"}').decode()

    @pytest.mark.parametrize(
        ('method', 'args', 'expected'),
        [
            ('by_type', ('Text',), {'finderType': 'ByType', 'type': 'Text'}),
            ('by_tooltip', ('Tip',), {'finderType': 'ByTooltipMessage', 'text': 'Tip'}),
            (
                'by_semantics_label',
                ('Add', True),
                {'finderType': 'BySemanticsLabel', 'isRegExp': True, 'label': 'Add'},
            ),
            ('page_back', (), {'finderType': 'PageBack'}),
        ],
    )
    def test_simple_finders(self, method, args, expected):
        assert _decode(getattr(FlutterFinder(), method)(*args)) == expected

    def test_by_descendant(self):
        finder = FlutterFinder()
        of, matching = finder.by_type('ListView'), finder.by_text('Item')
        result = _decode(finder.by_descendant(of, matching, match_root=True))
        assert result['finderType'] == 'Descendant'
        assert result['matchRoot'] == 'true'
        assert result['firstMatchOnly'] == 'false'
        assert json.loads(result['of']) == {'finderType': 'ByType', 'type': 'ListView'}
        assert json.loads(result['matching']) == {'finderType': 'ByText', 'text': 'Item'}

    def test_by_ancestor(self):
        finder = FlutterFinder()
        result = _decode(finder.by_ancestor(finder.by_text('a'), finder.by_type('Row'), first_match_only=True))
        assert result['finderType'] == 'Ancestor'
        assert result['firstMatchOnly'] == 'true'

    @httpretty.activate
    def test_element_id_is_the_finder(self):
        driver = generic_w3c_driver()
        finder = FlutterFinder().by_value_key('increment')
        element = flutter_element(driver, finder)
        assert isinstance(element, WebElement)
        assert element.id == finder
        httpretty.register_uri(
            httpretty.POST, appium_command(f'/session/1234567890/element/{finder}/click'), body='{"value": null}'
        )
        element.click()
        assert httpretty.last_request().path == f'/session/1234567890/element/{finder}/click'

    @httpretty.activate
    def test_element_id_with_a_slash_is_percent_encoded(self):
        finder = FlutterFinder().by_text('a?b')
        assert '/' in finder
        element = flutter_element(generic_w3c_driver(), finder)
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/element/' + finder.replace('/', '%2F') + '/click'),
            body='{"value": null}',
        )
        element.click()
        assert httpretty.last_request().path == f'/session/1234567890/element/{finder.replace("/", "%2F")}/click'
        assert element.id == finder

    def test_relative_finder_values_are_strings(self):
        finder = FlutterFinder()
        of = finder.by_value_key(3)
        matching = finder.by_semantics_label('Add')
        for result in (finder.by_descendant(of, matching), finder.by_ancestor(of, matching)):
            decoded = _decode(result)
            assert json.loads(decoded['of']) == {
                'finderType': 'ByValueKey',
                'keyValueString': '3',
                'keyValueType': 'int',
            }
            assert json.loads(decoded['matching']) == {
                'finderType': 'BySemanticsLabel',
                'isRegExp': 'false',
                'label': 'Add',
            }

    def test_relative_finder_needs_finder_ids(self):
        finder = FlutterFinder()
        with pytest.raises(ValueError, match='Not a Flutter finder id'):
            finder.by_descendant('not a finder', finder.by_text('x'))


class TestFlutterOptions:
    def test_true(self):
        class Options(AppiumOptions, FlutterOption): ...

        options = Options()
        options.flutter = True
        assert options.flutter is True
        assert options.to_capabilities()['appium:flutter'] is True

    def test_config_drops_unset_fields(self):
        class Options(AppiumOptions, FlutterOption): ...

        options = Options()
        options.flutter = FlutterConfig(vm_service_port=8283, connect_timeout=30000, initial_context=FlutterContext.NATIVE_APP)
        assert options.flutter == {
            'vmServicePort': 8283,
            'connectTimeout': 30000,
            'initialContext': 'NATIVE_APP',
        }

    def test_all_fields(self):
        config = FlutterConfig(
            vm_service_url='ws://127.0.0.1:1/ws',
            isolate_id='isolates/1',
            app_id='com.example',
            adb_port=5038,
            remote_adb_host='127.0.0.1',
        )
        assert config.to_dict() == {
            'vmServiceUrl': 'ws://127.0.0.1:1/ws',
            'isolateId': 'isolates/1',
            'appId': 'com.example',
            'adbPort': 5038,
            'remoteAdbHost': '127.0.0.1',
        }

    def test_mapping_and_none(self):
        class Options(AppiumOptions, FlutterOption): ...

        options = Options()
        options.flutter = {'vmServicePort': 1}
        assert options.flutter == {'vmServicePort': 1}
        options.flutter = None
        assert options.flutter is None
        assert 'appium:flutter' not in options.to_capabilities()

    def test_any_mapping_becomes_a_dict(self):
        class Options(AppiumOptions, FlutterOption): ...

        options = Options()
        options.flutter = MappingProxyType({'vmServicePort': 1})
        assert type(options.flutter) is dict

    def test_port_and_url_exclude_each_other(self):
        with pytest.raises(ValueError, match='vm_service_url'):
            FlutterConfig(vm_service_port=1, vm_service_url='ws://x')


class TestFlutterCommands:
    @httpretty.activate
    @pytest.mark.parametrize(
        ('call', 'script', 'args'),
        [
            (lambda f: f.wait_for('F'), 'flutter:waitFor', ['F']),
            (lambda f: f.wait_for('F', 100), 'flutter:waitFor', ['F', 100]),
            (lambda f: f.wait_for_absent('F', 100), 'flutter:waitForAbsent', ['F', 100]),
            (lambda f: f.wait_for_tappable('F'), 'flutter:waitForTappable', ['F']),
            (lambda f: f.check_condition('waitFor', 'F'), 'flutter:checkCondition', ['waitFor', 'F']),
            (lambda f: f.check_condition('waitFor', 'F', 1), 'flutter:checkCondition', ['waitFor', 'F', 1]),
            (lambda f: f.assert_visible('F', 10), 'flutter:assertVisible', ['F', 10]),
            (lambda f: f.assert_not_visible('F'), 'flutter:assertNotVisible', ['F']),
            (lambda f: f.assert_tappable('F'), 'flutter:assertTappable', ['F']),
            (
                lambda f: f.wait_for_condition('NoPendingFrameCondition'),
                'flutter:waitForCondition',
                ['NoPendingFrameCondition'],
            ),
            (lambda f: f.wait_until_no_transient_callbacks(), 'flutter:waitUntilNoTransientCallbacks', []),
            (lambda f: f.wait_until_no_transient_callbacks(5), 'flutter:waitUntilNoTransientCallbacks', [5]),
            (lambda f: f.wait_for_first_frame(), 'flutter:waitForFirstFrame', []),
            (lambda f: f.set_frame_sync(False), 'flutter:setFrameSync', [False]),
            (lambda f: f.set_frame_sync(True, 10), 'flutter:setFrameSync', [True, 10]),
            (lambda f: f.click_element('F'), 'flutter:clickElement', ['F', {}]),
            (lambda f: f.click_element('F', 50), 'flutter:clickElement', ['F', {'timeout': 50}]),
            (lambda f: f.long_tap('F'), 'flutter:longTap', ['F', {}]),
            (
                lambda f: f.long_tap('F', 500, 30),
                'flutter:longTap',
                ['F', {'durationMilliseconds': 500, 'frequency': 30}],
            ),
            (lambda f: f.enter_text('abc'), 'flutter:enterText', ['abc']),
            (lambda f: f.set_text_entry_emulation(True), 'flutter:setTextEntryEmulation', [True]),
            (lambda f: f.send_text_input_action('done'), 'flutter:sendTextInputAction', ['done']),
            (
                lambda f: f.scroll_by('F', 0, -200, 200),
                'flutter:scroll',
                ['F', {'dx': 0, 'dy': -200, 'durationMilliseconds': 200}],
            ),
            (
                lambda f: f.scroll_into_view('F', alignment=0.5),
                'flutter:scrollIntoView',
                ['F', {'alignment': 0.5}],
            ),
            (
                lambda f: f.scroll_until_visible('L', 'I', dyScroll=-200, waitTimeoutMilliseconds=9000),
                'flutter:scrollUntilVisible',
                ['L', {'item': 'I', 'dyScroll': -200, 'waitTimeoutMilliseconds': 9000}],
            ),
            (
                lambda f: f.scroll_until_tappable('L', 'I', dxScroll=100),
                'flutter:scrollUntilTappable',
                ['L', {'item': 'I', 'dxScroll': 100}],
            ),
            (lambda f: f.get_center('F'), 'flutter:getCenter', ['F']),
            (lambda f: f.get_top_left('F'), 'flutter:getTopLeft', ['F']),
            (lambda f: f.get_top_right('F'), 'flutter:getTopRight', ['F']),
            (lambda f: f.get_bottom_left('F'), 'flutter:getBottomLeft', ['F']),
            (lambda f: f.get_bottom_right('F'), 'flutter:getBottomRight', ['F']),
            (lambda f: f.get_offset('F', 'center'), 'flutter:getOffset', ['F', {'offsetType': 'center'}]),
            (lambda f: f.get_layer_tree(), 'flutter:getLayerTree', []),
            (lambda f: f.get_layer_tree(1000), 'flutter:getLayerTree', [1000]),
            (lambda f: f.get_render_tree(), 'flutter:getRenderTree', []),
            (
                lambda f: f.get_widget_diagnostics('F', subtree_depth=2),
                'flutter:getWidgetDiagnostics',
                ['F', {'subtreeDepth': 2}],
            ),
            (
                lambda f: f.get_render_object_diagnostics('F', include_properties=False),
                'flutter:getRenderObjectDiagnostics',
                ['F', {'includeProperties': False}],
            ),
            (lambda f: f.set_semantics(True), 'flutter:setSemantics', [True]),
            (lambda f: f.get_semantics_id('F'), 'flutter:getSemanticsId', ['F']),
            (lambda f: f.check_health(), 'flutter:checkHealth', []),
            (lambda f: f.get_vm_service_url(), 'flutter:getVMServiceUrl', []),
            (lambda f: f.get_vm_info(), 'flutter:getVMInfo', []),
            (lambda f: f.get_isolate(), 'flutter:getIsolate', []),
            (lambda f: f.get_isolate('isolates/1'), 'flutter:getIsolate', ['isolates/1']),
            (lambda f: f.set_isolate_id('isolates/2'), 'flutter:setIsolateId', ['isolates/2']),
            (lambda f: f.clear_timeline(), 'flutter:clearTimeline', []),
            (lambda f: f.force_gc(), 'flutter:forceGC', []),
            (lambda f: f.connect_observatory_ws_url(), 'flutter:connectObservatoryWsUrl', []),
            (lambda f: f.request_data('ping'), 'flutter:requestData', ['ping']),
            (
                lambda f: f.get_text_with_command_extension({'findBy': 'k'}),
                'flutter:getTextWithCommandExtension',
                [{'findBy': 'k'}],
            ),
            (
                lambda f: f.drag_and_drop_with_command_extension({'source': 'a'}),
                'flutter:dragAndDropWithCommandExtension',
                [{'source': 'a'}],
            ),
            (
                lambda f: f.custom_command_extension('my_cmd'),
                'flutter:customCommandExtension',
                [{'command': 'my_cmd', 'args': {}}],
            ),
            (lambda f: f.execute_flutter('something', 1, 'a'), 'flutter:something', [1, 'a']),
        ],
    )
    def test_wire(self, call, script, args):
        _register()
        flutter = _flutter()
        call(flutter)
        assert_last_wire('POST', SCRIPT, {'script': script, 'args': args})

    @httpretty.activate
    def test_returns_the_value(self):
        _register({'dx': 1.5, 'dy': 2})
        flutter = _flutter()
        assert flutter.get_center('F') == {'dx': 1.5, 'dy': 2}

    @httpretty.activate
    def test_web_element_is_sent_as_w3c_element_only(self):
        _register()
        flutter = _flutter()
        element = flutter.element(FlutterFinder().by_text('Add'))
        flutter.wait_for(element, 100)
        assert_last_wire('POST', SCRIPT, {'script': 'flutter:waitFor', 'args': [{W3C_ELEMENT: element.id}, 100]})

    @httpretty.activate
    @pytest.mark.parametrize('method', ['wait_for', 'wait_for_absent', 'wait_for_tappable'])
    def test_wait_returns_the_given_element(self, method):
        flutter = _flutter()
        element = flutter.element(FlutterFinder().by_text('a?b'))
        assert '/' in element.id
        # the plugin echoes the element as a W3C reference, which the client turns into a plain WebElement
        _register({W3C_ELEMENT: element.id})
        returned = getattr(flutter, method)(element)
        assert returned is element
        httpretty.register_uri(
            httpretty.POST,
            appium_command('/session/1234567890/element/' + element.id.replace('/', '%2F') + '/click'),
            body='{"value": null}',
        )
        returned.click()
        assert '%2F' in httpretty.last_request().path

    @httpretty.activate
    def test_mixin_on_a_driver(self):
        class FlutterDriver(WebDriver, FlutterMixin): ...

        driver = mock_session(FlutterDriver)
        _register('ok')
        assert driver.check_health() == 'ok'
        assert_last_wire('POST', SCRIPT, {'script': 'flutter:checkHealth', 'args': []})

    def test_does_not_shadow_the_driver_commands(self):
        own = {n for n in vars(FlutterMixin) if not n.startswith('_')}
        assert not own & {n for n in dir(WebDriver) if not n.startswith('_')}
