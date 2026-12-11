"""Contract test of the extension API: everything a third-party driver or plugin client needs, with public modules only."""

import ast
import json
import re
from pathlib import Path

import httpretty
import pytest

from acme_appium import AcmeBy, AcmeDriver, AcmeLogsMixin, AcmeLogsPlugin, AcmeOptions
from appium.webdriver.clash_policy import ClashPolicy
from appium.webdriver.webdriver import WebDriver
from appium_testkit.mock_server import SESSION_ID, appium_command, generic_w3c_driver, mock_session
from appium_testkit.wire import assert_last_wire, last_wire

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parents[1] / 'src' / 'acme_appium'


def _driver() -> AcmeDriver:
    return mock_session(AcmeDriver, AcmeOptions(), {'platformName': 'Acme'})


def _register(method: str, path: str, value) -> None:
    httpretty.register_uri(method, appium_command(f'/session/{SESSION_ID}{path}'), body=json.dumps({'value': value}))


@httpretty.activate
def test_options_send_the_capabilities_of_the_driver():
    options = AcmeOptions()
    options.device_serial = 'ACME-1'
    mock_session(AcmeDriver, options)

    _, _, body = last_wire()
    assert body['capabilities']['alwaysMatch'] == {
        'platformName': 'Acme',
        'appium:automationName': 'Acme',
        'appium:deviceSerial': 'ACME-1',
    }


@httpretty.activate
def test_a_mobile_command_method_sends_execute_script():
    driver = _driver()
    _register('POST', '/execute/sync', None)

    driver.beep(2)

    assert_last_wire('POST', '/session/$sessionId/execute/sync', {'script': 'mobile: beep', 'args': [{'times': 2}]})


@httpretty.activate
def test_a_mixin_command_is_registered_with_its_own_route():
    driver = _driver()
    _register('GET', '/acme/battery', 87)

    assert driver.battery_level() == 87
    assert_last_wire('GET', '/session/$sessionId/acme/battery')


@httpretty.activate
def test_a_locator_class_extends_appium_by_and_keeps_the_strategy_name():
    driver = _driver()
    _register('POST', '/element', {'element-6066-11e4-a52e-4f735466cecf': 'el-1'})

    driver.find_element(AcmeBy.ACME_LABEL, 'Power')

    assert_last_wire('POST', '/session/$sessionId/element', {'using': '-acme label', 'value': 'Power'})
    assert AcmeBy.ACCESSIBILITY_ID == 'accessibility id'


@httpretty.activate
def test_driver_commands_do_not_leak_between_sessions():
    first, second = _driver(), generic_w3c_driver()

    assert first.command_executor.get_command('acmeBatteryLevel') is not None
    assert second.command_executor.get_command('acmeBatteryLevel') is None


@httpretty.activate
def test_a_plugin_registers_its_route_on_the_driver_it_wraps_only():
    driver, other = generic_w3c_driver(), generic_w3c_driver()
    plugin = AcmeLogsPlugin(driver)
    _register('GET', '/acme/logs', ['line 1'])

    assert plugin.acme_logs() == ['line 1']
    assert_last_wire('GET', '/session/$sessionId/acme/logs')
    assert other.command_executor.get_command('acmeLogs') is None


@httpretty.activate
def test_a_plugin_mixin_works_in_a_custom_driver_class():
    class MyDriver(AcmeDriver, AcmeLogsMixin):
        pass

    driver = mock_session(MyDriver, AcmeOptions())
    _register('GET', '/acme/logs', ['line 1'])

    assert driver.acme_logs() == ['line 1']


@httpretty.activate
def test_clash_policies_decide_what_happens_to_a_taken_command_name():
    driver = generic_w3c_driver()
    driver.add_commands({'acmeLogs': ('POST', '/session/$sessionId/other')})

    with pytest.raises(ValueError, match='acmeLogs'):
        AcmeLogsPlugin(driver)
    AcmeLogsPlugin(driver, ClashPolicy.KEEP_EXISTING)
    assert tuple(driver.command_executor.get_command('acmeLogs')) == ('POST', '/session/$sessionId/other')
    AcmeLogsPlugin(driver, ClashPolicy.REPLACE)
    assert tuple(driver.command_executor.get_command('acmeLogs')) == ('GET', '/session/$sessionId/acme/logs')


def test_the_driver_class_is_a_webdriver():
    assert issubclass(AcmeDriver, WebDriver)


def _public_core_modules() -> set[str]:
    page = (ROOT / 'docs' / 'extending' / 'public-modules.md').read_text(encoding='utf-8')
    section = page.split('## Public core modules\n', 1)[1].split('\n## ', 1)[0]
    return set(re.findall(r'^- `(appium[\w.]*)`', section, flags=re.MULTILINE))


def _imported_modules(path: Path):
    for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            yield node.module
        elif isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)


@pytest.mark.parametrize('path', sorted(PACKAGE.glob('*.py')), ids=lambda p: p.name)
def test_only_public_core_modules_are_imported(path):
    public = _public_core_modules()
    core_imports = {m for m in _imported_modules(path) if m == 'appium' or m.startswith('appium.')}

    assert core_imports <= public, f'not public: {sorted(core_imports - public)}'
