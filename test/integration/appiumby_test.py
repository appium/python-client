import pytest
from selenium.webdriver.common.by import By

from appium.drivers.espresso import EspressoBy
from appium.drivers.flutter_integration import FlutterBy
from appium.drivers.linux import LinuxBy
from appium.drivers.mac2 import Mac2By
from appium.drivers.uiautomator2 import UiAutomator2By
from appium.drivers.wincore import WincoreBy
from appium.drivers.xcuitest import XCUITestBy
from appium.plugins.images import ImagesBy
from appium.webdriver.common.appiumby import AppiumBy

ALL_BY = [UiAutomator2By, EspressoBy, XCUITestBy, Mac2By, LinuxBy, WincoreBy, FlutterBy, ImagesBy]


def test_core_has_only_cross_platform_strategies():
    own = {k for k in vars(AppiumBy) if k.isupper()}
    assert own == {'ACCESSIBILITY_ID'}
    assert AppiumBy.ACCESSIBILITY_ID == 'accessibility id'
    assert AppiumBy.XPATH == By.XPATH


@pytest.mark.parametrize('by', ALL_BY)
def test_driver_by_extends_core(by):
    assert issubclass(by, AppiumBy)
    assert by.ACCESSIBILITY_ID == 'accessibility id'
    assert by.ID == By.ID


@pytest.mark.parametrize(
    ('by', 'name', 'wire'),
    [
        (UiAutomator2By, 'ANDROID_PREDICATE', '-android predicate string'),
        (UiAutomator2By, 'ANDROID_CLASS_CHAIN', '-android class chain'),
        (EspressoBy, 'ANDROID_VIEWTAG', '-android viewtag'),
        (EspressoBy, 'ANDROID_DATA_MATCHER', '-android datamatcher'),
        (EspressoBy, 'ANDROID_VIEW_MATCHER', '-android viewmatcher'),
        (EspressoBy, 'ANDROID_TEXT', 'text'),
        (XCUITestBy, 'IOS_PREDICATE', '-ios predicate string'),
        (XCUITestBy, 'IOS_CLASS_CHAIN', '-ios class chain'),
        (Mac2By, 'IOS_PREDICATE', '-ios predicate string'),
        (Mac2By, 'IOS_CLASS_CHAIN', '-ios class chain'),
        (LinuxBy, 'LINUX_PREDICATE', '-linux predicate string'),
        (LinuxBy, 'LINUX_CLASS_CHAIN', '-linux class chain'),
        (WincoreBy, 'WINDOWS_UI_AUTOMATION', '-windows uiautomation'),
        (FlutterBy, 'FLUTTER_INTEGRATION_SEMANTICS_LABEL', '-flutter semantics label'),
        (FlutterBy, 'FLUTTER_INTEGRATION_TYPE', '-flutter type'),
        (FlutterBy, 'FLUTTER_INTEGRATION_KEY', '-flutter key'),
        (FlutterBy, 'FLUTTER_INTEGRATION_TEXT', '-flutter text'),
        (FlutterBy, 'FLUTTER_INTEGRATION_TEXT_CONTAINING', '-flutter text containing'),
        (ImagesBy, 'IMAGE', '-image'),
    ],
)
def test_driver_strategies(by, name, wire):
    assert getattr(by, name) == wire


def test_of_returns_the_given_strategy():
    assert AppiumBy.of('-my strategy') == '-my strategy'
    assert UiAutomator2By.of('-custom') == '-custom'


@pytest.mark.parametrize('invalid', ['', '  ', None, 1])
def test_of_rejects_invalid_strategy(invalid):
    with pytest.raises(ValueError, match='non-empty string'):
        AppiumBy.of(invalid)
