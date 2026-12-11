import pytest

from appium.drivers.espresso import EspressoOptions
from appium.drivers.uiautomator2 import UiAutomator2Options
from appium.drivers.xcuitest import XCUITestOptions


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
