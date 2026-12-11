import json

import httpretty
import pytest

from appium.webdriver.clash_policy import ClashPolicy
from appium.webdriver.extensions.settings import Settings
from appium.webdriver.webdriver import ExtensionBase, WebDriver
from test.unit.helper.test_helper import (
    appium_command,
    generic_w3c_driver,
    generic_w3c_driver_with_extensions,
    get_httpretty_request_body,
)


def _extension(name: str, method: str = 'get', url: str = '/session/$sessionId/custom', policy=ClashPolicy.FAIL):
    class Custom(ExtensionBase):
        clash_policy = policy

        def method_name(self):
            return name

        def add_command(self):
            return method, url

    setattr(Custom, name, lambda self: self.execute()['value'])
    return Custom


class TestAddCommands:
    @httpretty.activate
    def test_registers_command_for_this_driver(self):
        driver = generic_w3c_driver()
        driver.add_commands({'my_cmd': ('post', '/session/$sessionId/my/path')})
        httpretty.register_uri(httpretty.POST, appium_command('/session/1234567890/my/path'), body=json.dumps({'value': 1}))

        assert driver.execute('my_cmd', {'a': 1})['value'] == 1
        assert get_httpretty_request_body(httpretty.last_request()) == {'a': 1}

    @httpretty.activate
    def test_commands_do_not_leak_between_drivers(self):
        first, second = generic_w3c_driver(), generic_w3c_driver()
        first.add_commands({'only_first': ('GET', '/session/$sessionId/x')})

        assert first.command_executor.get_command('only_first') is not None
        assert second.command_executor.get_command('only_first') is None

    @httpretty.activate
    def test_same_definition_twice_is_a_noop(self):
        driver = generic_w3c_driver()
        driver.add_commands({'dup': ('GET', '/a')})
        driver.add_commands({'dup': ('get', '/a')})

    @httpretty.activate
    def test_clash_fails_by_default(self):
        driver = generic_w3c_driver()
        driver.add_commands({'dup': ('GET', '/a')})
        with pytest.raises(ValueError, match='dup'):
            driver.add_commands({'dup': ('GET', '/b')})
        assert driver.command_executor.get_command('dup') == ('GET', '/a')

    @httpretty.activate
    def test_w3c_command_names_are_taken(self):
        driver = generic_w3c_driver()
        with pytest.raises(ValueError, match='screenshot'):
            driver.add_commands({'screenshot': ('GET', '/other')})

    @httpretty.activate
    def test_keep_existing(self):
        driver = generic_w3c_driver()
        driver.add_commands({'dup': ('GET', '/a')})
        driver.add_commands({'dup': ('GET', '/b')}, policy=ClashPolicy.KEEP_EXISTING)
        assert driver.command_executor.get_command('dup') == ('GET', '/a')

    @httpretty.activate
    def test_replace_changes_only_this_driver(self):
        first, second = generic_w3c_driver(), generic_w3c_driver()
        first.add_commands({'dup': ('GET', '/a')})
        second.add_commands({'dup': ('GET', '/a')})
        first.add_commands({'dup': ('POST', '/b')}, policy=ClashPolicy.REPLACE)

        assert first.command_executor.get_command('dup') == ('POST', '/b')
        assert second.command_executor.get_command('dup') == ('GET', '/a')


class TestExtensions:
    @httpretty.activate
    def test_extension_is_bound_to_the_instance_not_the_class(self):
        with_ext = generic_w3c_driver_with_extensions([_extension('ext_only')])
        without_ext = generic_w3c_driver()

        assert hasattr(with_ext, 'ext_only')
        assert not hasattr(without_ext, 'ext_only')
        assert not hasattr(WebDriver, 'ext_only')

    @httpretty.activate
    def test_delete_extensions_only_affects_this_instance(self):
        extensions = [_extension('ext_two')]
        first = generic_w3c_driver_with_extensions(extensions)
        second = generic_w3c_driver_with_extensions(extensions)

        first.delete_extensions()

        assert not hasattr(first, 'ext_two')
        assert hasattr(second, 'ext_two')

    @httpretty.activate
    def test_extension_cannot_shadow_a_driver_method_by_default(self):
        with pytest.raises(ValueError, match='quit'):
            generic_w3c_driver_with_extensions([_extension('quit')])

    @httpretty.activate
    def test_replace_shadows_the_method_on_that_instance_only(self):
        driver = generic_w3c_driver_with_extensions([_extension('get_settings', policy=ClashPolicy.REPLACE)])
        other = generic_w3c_driver()

        assert driver.get_settings.__func__ is not Settings.get_settings
        assert other.get_settings.__func__ is Settings.get_settings

        driver.delete_extensions()
        assert driver.get_settings.__func__ is Settings.get_settings

    @httpretty.activate
    def test_keep_existing_skips_the_extension(self):
        driver = generic_w3c_driver_with_extensions([_extension('get_settings', policy=ClashPolicy.KEEP_EXISTING)])

        assert driver.get_settings.__func__ is Settings.get_settings
