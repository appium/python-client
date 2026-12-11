import textwrap

import pytest

from tools.migrate_v6_to_v7.cli import main, migrate_source


def _migrate(source: str, driver: str | None = None) -> tuple[str, list[str]]:
    migrated, findings = migrate_source(textwrap.dedent(source), driver)
    return migrated, [f.message for f in findings]


class TestImports:
    def test_options_move_to_their_drivers(self):
        migrated, findings = _migrate(
            """
            from appium.options.android import EspressoOptions, UiAutomator2Options
            from appium.options.ios import SafariOptions, XCUITestOptions
            from appium.options.mac import Mac2Options
            from appium.options.gecko import GeckoOptions
            from appium.options.windows import WincoreOptions
            from appium.options.flutter_integration import FlutterOptions
            """
        )
        assert 'from appium.drivers.espresso import EspressoOptions' in migrated
        assert 'from appium.drivers.uiautomator2 import UiAutomator2Options' in migrated
        assert 'from appium.drivers.safari import SafariOptions' in migrated
        assert 'from appium.drivers.xcuitest import XCUITestOptions' in migrated
        assert 'from appium.drivers.mac2 import Mac2Options' in migrated
        assert 'from appium.drivers.gecko import GeckoOptions' in migrated
        assert 'from appium.drivers.wincore import WincoreOptions' in migrated
        assert 'from appium.drivers.flutter_integration import FlutterOptions' in migrated
        assert 'appium.options' not in migrated
        assert findings == []

    def test_old_deep_module_paths(self):
        migrated, _ = _migrate('from appium.options.android.uiautomator2.base import UiAutomator2Options\n')
        assert migrated == 'from appium.drivers.uiautomator2 import UiAutomator2Options\n'

    def test_unrelated_names_stay_in_the_old_import(self):
        migrated, _ = _migrate('from appium.options.android import UiAutomator2Options, Something\n')
        assert migrated == (
            'from appium.options.android import Something\nfrom appium.drivers.uiautomator2 import UiAutomator2Options\n'
        )

    def test_terminology_renames(self):
        migrated, _ = _migrate(
            """
            from appium.webdriver.mobilecommand import MobileCommand
            from appium.webdriver.errorhandler import MobileErrorHandler
            from appium.webdriver.switch_to import MobileSwitchTo

            handler = MobileErrorHandler()
            print(MobileCommand.CLEAR, MobileSwitchTo, obj.MobileCommand)
            """
        )
        assert 'from appium.webdriver.appium_command import AppiumCommand' in migrated
        assert 'from appium.webdriver.errorhandler import AppiumErrorHandler' in migrated
        assert 'from appium.webdriver.switch_to import AppiumSwitchTo' in migrated
        assert 'handler = AppiumErrorHandler()' in migrated
        assert 'print(AppiumCommand.CLEAR, AppiumSwitchTo, obj.MobileCommand)' in migrated

    def test_internal_helpers_and_flutter_extensions(self):
        migrated, _ = _migrate(
            """
            from appium.common.helper import library_version
            from appium.webdriver.extensions.flutter_integration.flutter_commands import FlutterCommand
            """
        )
        assert 'from appium._internal.helper import library_version' in migrated
        assert 'from appium.drivers.flutter_integration.extensions.flutter_commands import FlutterCommand' in migrated

    def test_shared_modules_need_the_driver(self):
        source = 'from appium.webdriver.extensions.android.nativekey import AndroidKey\n'
        migrated, findings = _migrate(source)
        assert migrated == source
        assert len(findings) == 1 and 'espresso, uiautomator2' in findings[0]

        migrated, findings = _migrate(source, driver='uiautomator2')
        assert migrated == 'from appium.drivers.uiautomator2.extensions.nativekey import AndroidKey\n'
        assert findings == []

    def test_shared_module_with_a_driver_that_does_not_serve_it_is_reported(self):
        source = 'from appium.webdriver.extensions.android.nativekey import AndroidKey\n'
        migrated, findings = _migrate(source, driver='xcuitest')
        assert migrated == source
        assert findings

    def test_removed_and_deep_imports_are_reported(self):
        migrated, findings = _migrate(
            """
            from appium.options.windows import WindowsOptions
            from appium.options.android.common.app.app_package_option import AppPackageOption
            from appium.options.common.udid_option import UdidOption
            from appium.options.common.base import AppiumOptions
            """
        )
        assert len(findings) == 3
        assert any('WindowsOptions' in f for f in findings)
        assert any('app_package_option' in f for f in findings)
        assert any('udid_option' in f for f in findings)
        assert 'appium.options.common.base' in migrated


class TestUsages:
    def test_remote_becomes_the_driver_class_of_the_options(self):
        migrated, findings = _migrate(
            """
            from appium import webdriver
            from appium.options.android import UiAutomator2Options

            options = UiAutomator2Options().load_capabilities(caps)
            driver = webdriver.Remote('http://127.0.0.1:4723', options=options)
            other = webdriver.Remote(options=UiAutomator2Options())
            """
        )
        assert "driver = UiAutomator2Driver('http://127.0.0.1:4723', options=options)" in migrated
        assert 'other = UiAutomator2Driver(options=UiAutomator2Options())' in migrated
        assert 'from appium.drivers.uiautomator2 import UiAutomator2Driver' in migrated
        assert findings == []

    def test_remote_without_evident_options_is_reported(self):
        source = 'from appium import webdriver\ndriver = webdriver.Remote(options=get_options())\n'
        migrated, findings = _migrate(source)
        assert migrated == source
        assert len(findings) == 1

    def test_options_in_a_function_parameter_annotation(self):
        migrated, _ = _migrate(
            """
            from appium import webdriver
            from appium.options.ios import XCUITestOptions

            def create(options: XCUITestOptions):
                return webdriver.Remote(options=options)
            """
        )
        assert 'return XCUITestDriver(options=options)' in migrated

    def test_conflicting_assignments_are_not_guessed(self):
        _, findings = _migrate(
            """
            from appium import webdriver
            from appium.options.android import EspressoOptions, UiAutomator2Options

            options = UiAutomator2Options()
            options = EspressoOptions()
            driver = webdriver.Remote(options=options)
            """
        )
        assert len(findings) == 1

    def test_locators_go_to_the_driver_by_class(self):
        migrated, _ = _migrate(
            """
            from appium.webdriver.common.appiumby import AppiumBy

            driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, 'x')
            driver.find_element(AppiumBy.ANDROID_VIEW_MATCHER, 'x')
            driver.find_element(AppiumBy.IOS_PREDICATE, 'x')
            driver.find_element(AppiumBy.IMAGE, 'x')
            driver.find_element(AppiumBy.WINDOWS_UI_AUTOMATION, 'x')
            driver.find_element(AppiumBy.FLUTTER_INTEGRATION_KEY, 'x')
            driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'x')
            """
        )
        assert 'UiAutomator2By.ANDROID_UIAUTOMATOR' in migrated
        assert 'EspressoBy.ANDROID_VIEW_MATCHER' in migrated
        assert 'XCUITestBy.IOS_PREDICATE' in migrated
        assert 'ImagesBy.IMAGE' in migrated
        assert 'WincoreBy.WINDOWS_UI_AUTOMATION' in migrated
        assert 'FlutterBy.FLUTTER_INTEGRATION_KEY' in migrated
        assert 'AppiumBy.ACCESSIBILITY_ID' in migrated
        assert 'from appium.drivers.xcuitest import XCUITestBy' in migrated

    def test_mac2_driver_sends_the_ios_locators_to_mac2by(self):
        migrated, _ = _migrate('driver.find_element(AppiumBy.IOS_CLASS_CHAIN, "x")\n', driver='mac2')
        assert 'Mac2By.IOS_CLASS_CHAIN' in migrated
        assert 'from appium.drivers.mac2 import Mac2By' in migrated

    def test_custom_locator_uses_of(self):
        migrated, _ = _migrate("driver.find_element(AppiumBy.CUSTOM, 'x')\n")
        assert "AppiumBy.of('-custom')" in migrated

    def test_plugin_methods_are_wrapped(self):
        migrated, findings = _migrate(
            """
            score = driver.get_images_similarity(a, b)
            found = self.driver.find_image_occurrence(a, b, multiple=True)
            res = driver.execute_driver(script='return 1')
            make().execute_driver(script='x')
            """
        )
        assert 'score = ImagesPlugin(driver).get_images_similarity(a, b)' in migrated
        assert 'found = ImagesPlugin(self.driver).find_image_occurrence(a, b, multiple=True)' in migrated
        assert "res = ExecuteDriverPlugin(driver).execute_driver(script='return 1')" in migrated
        assert 'from appium.plugins.images import ImagesPlugin' in migrated
        assert 'from appium.plugins.execute_driver import ExecuteDriverPlugin' in migrated
        assert len(findings) == 1  # the call on a call result

    def test_execute_driver_result_type(self):
        migrated, _ = _migrate(
            """
            from appium.webdriver.extensions.execute_driver import ExecuteDriver

            def run() -> ExecuteDriver.Result: ...
            """
        )
        assert '-> ExecuteDriverResult' in migrated
        assert 'from appium.plugins.execute_driver import ExecuteDriverMixin' in migrated
        assert 'ExecuteDriverResult' in migrated.split('import', 3)[-1] or 'import ExecuteDriverResult' in migrated

    def test_removed_xcuitest_capabilities_are_reported(self):
        _, findings = _migrate('options.launch_with_idb = True\nprint(options.wait_for_quiescence)\n')
        assert len(findings) == 2

    def test_new_imports_go_after_the_existing_ones_and_the_docstring(self):
        migrated, _ = _migrate(
            '''
            """Docs."""
            from appium.webdriver.common.appiumby import AppiumBy

            x = AppiumBy.IMAGE
            '''
        )
        lines = migrated.strip().splitlines()
        assert lines[0] == '"""Docs."""'
        assert lines[2] == 'from appium.plugins.images import ImagesBy'


@pytest.mark.parametrize(
    'source',
    [
        'from appium.options.android import UiAutomator2Options\nfrom appium import webdriver\n'
        'driver = webdriver.Remote(options=UiAutomator2Options())\n'
        'driver.find_element(AppiumBy.IMAGE, "x")\nuse(MobileCommand.CLEAR)\n'
        'driver.execute_driver(script="x")\n',
        'from appium.webdriver.extensions.android.nativekey import AndroidKey\n',
    ],
)
def test_migration_is_idempotent(source):
    once, _ = migrate_source(source)
    twice, _ = migrate_source(once)
    assert once == twice


class TestCli:
    def test_dry_run_prints_a_diff_and_leaves_the_file(self, tmp_path, capsys):
        target = tmp_path / 'test_a.py'
        target.write_text('from appium.options.android import UiAutomator2Options\n')

        assert main([str(tmp_path)]) == 0

        assert target.read_text() == 'from appium.options.android import UiAutomator2Options\n'
        assert '+from appium.drivers.uiautomator2 import UiAutomator2Options' in capsys.readouterr().out

    def test_write_applies_the_changes(self, tmp_path):
        target = tmp_path / 'test_a.py'
        target.write_text('from appium.options.android import UiAutomator2Options\n')

        main(['--write', str(target)])

        assert target.read_text() == 'from appium.drivers.uiautomator2 import UiAutomator2Options\n'

    def test_check_fails_when_something_would_change(self, tmp_path):
        (tmp_path / 'a.py').write_text('from appium.options.ios import XCUITestOptions\n')
        (tmp_path / 'b.py').write_text('x = 1\n')

        assert main(['--check', str(tmp_path / 'b.py')]) == 0
        assert main(['--check', str(tmp_path)]) == 1

    def test_unparsable_files_are_skipped(self, tmp_path, capsys):
        (tmp_path / 'broken.py').write_text('def (:\n')

        assert main([str(tmp_path)]) == 0
        assert 'cannot parse' in capsys.readouterr().err
