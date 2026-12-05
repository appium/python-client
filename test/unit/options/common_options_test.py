import pytest

from appium.options.android import EspressoOptions, UiAutomator2Options
from appium.options.common.base import AppiumOptions
from appium.options.ios import XCUITestOptions
from appium.options.windows import WincoreOptions


@pytest.mark.parametrize('options_class', [UiAutomator2Options, EspressoOptions, XCUITestOptions])
def test_auto_web_view_uses_driver_capability_name(options_class):
    options = options_class()
    assert options.auto_web_view is None

    options.auto_web_view = True

    assert options.auto_web_view is True
    # Drivers read `autoWebview`. A differently cased key is ignored by the server.
    assert options.to_capabilities()['appium:autoWebview'] is True
    assert 'appium:autoWebView' not in options.to_capabilities()
    assert options.to_w3c()['capabilities']['alwaysMatch']['appium:autoWebview'] is True


@pytest.mark.parametrize('options_class', [UiAutomator2Options, EspressoOptions, XCUITestOptions, WincoreOptions])
@pytest.mark.parametrize('cap_name', ['automationName', 'appium:automationName'])
def test_default_unprefixed_capability_can_be_overridden_and_cleared(options_class, cap_name):
    options = options_class()
    default_name = options.automation_name
    assert default_name is not None
    assert options.get_capability('appium:automationName') == default_name

    options.set_capability(cap_name, 'CustomAutomation')
    assert options.automation_name == 'CustomAutomation'
    assert options.get_capability('automationName') == 'CustomAutomation'
    assert options.get_capability('appium:automationName') == 'CustomAutomation'
    assert 'automationName' not in options.to_capabilities()
    assert options.to_capabilities()['appium:automationName'] == 'CustomAutomation'
    assert options.to_w3c()['capabilities']['alwaysMatch']['appium:automationName'] == 'CustomAutomation'

    options.set_capability(cap_name, None)
    assert options.automation_name is None
    assert options.get_capability('automationName') is None
    assert options.get_capability('appium:automationName') is None
    assert 'automationName' not in options.to_capabilities()
    assert 'appium:automationName' not in options.to_capabilities()
    assert 'appium:automationName' not in options.to_w3c()['capabilities']['alwaysMatch']


def test_w3c_capability_not_aliased_to_appium_prefix():
    options = AppiumOptions()
    options.set_capability('platformName', 'Android')

    assert options.get_capability('appium:platformName') is None

    options.set_capability('appium:platformName', 'Custom')
    assert options.get_capability('platformName') == 'Android'
    assert options.get_capability('appium:platformName') == 'Custom'

    options.set_capability('appium:platformName', None)
    assert options.get_capability('platformName') == 'Android'
    assert options.get_capability('appium:platformName') is None
