"""Samples of docs/getting-started/first-session.md; each section is included into the page."""

# --8<-- [start:pytest]
# Python/Pytest
from collections.abc import Callable, Generator
from typing import Any

import pytest

from appium import webdriver
from appium.drivers.uiautomator2 import UiAutomator2Options
from appium.drivers.xcuitest import XCUITestOptions
from appium.webdriver.appium_service import AppiumService
from appium.webdriver.common.appiumby import AppiumBy
from appium.webdriver.webdriver import WebDriver

APPIUM_PORT = 4723
APPIUM_HOST = '127.0.0.1'


# HINT: fixtures below could be extracted into conftest.py
# HINT: and shared across all tests in the suite
@pytest.fixture(scope='session')
def appium_service() -> Generator[AppiumService, None, None]:
    service = AppiumService()
    service.start(
        # Check the output of `appium server --help` for the complete list of
        # server command line arguments
        args=['--address', APPIUM_HOST, '-p', str(APPIUM_PORT)],
        timeout_ms=20000,
    )
    yield service
    service.stop()


def create_ios_driver(custom_opts: dict[str, Any] | None = None) -> WebDriver:
    options = XCUITestOptions()
    options.platform_version = '13.4'
    options.udid = '123456789ABC'
    if custom_opts is not None:
        options.load_capabilities(custom_opts)
    return webdriver.Remote(f'http://{APPIUM_HOST}:{APPIUM_PORT}', options=options)


def create_android_driver(custom_opts: dict[str, Any] | None = None) -> WebDriver:
    options = UiAutomator2Options()
    options.platform_version = '10'
    options.udid = '123456789ABC'
    if custom_opts is not None:
        options.load_capabilities(custom_opts)
    return webdriver.Remote(f'http://{APPIUM_HOST}:{APPIUM_PORT}', options=options)


@pytest.fixture
def ios_driver_factory() -> Callable[..., WebDriver]:
    return create_ios_driver


@pytest.fixture
def ios_driver() -> Generator[WebDriver, None, None]:
    # prefer this fixture if there is no need to customize driver options in tests
    driver = create_ios_driver()
    yield driver
    driver.quit()


@pytest.fixture
def android_driver_factory() -> Callable[..., WebDriver]:
    return create_android_driver


@pytest.fixture
def android_driver() -> Generator[WebDriver, None, None]:
    # prefer this fixture if there is no need to customize driver options in tests
    driver = create_android_driver()
    yield driver
    driver.quit()


def test_ios_click(appium_service: AppiumService, ios_driver_factory: Callable[..., WebDriver]) -> None:
    # Usage of the context manager ensures the driver session is closed properly
    # after the test completes. Otherwise, make sure to call `driver.quit()` on teardown.
    with ios_driver_factory({'appium:app': '/path/to/app/UICatalog.app.zip'}) as driver:
        el = driver.find_element(by=AppiumBy.ACCESSIBILITY_ID, value='item')
        el.click()


def test_android_click(appium_service: AppiumService, android_driver_factory: Callable[..., WebDriver]) -> None:
    # Usage of the context manager ensures the driver session is closed properly
    # after the test completes. Otherwise, make sure to call `driver.quit()` on teardown.
    with android_driver_factory(
        {
            'appium:app': '/path/to/app/test-app.apk',
            'appium:udid': '567890',
        }
    ) as driver:
        el = driver.find_element(by=AppiumBy.ACCESSIBILITY_ID, value='item')
        el.click()


# --8<-- [end:pytest]
