"""Samples of docs/concepts/local-server.md; each section is included into the page."""

import subprocess
from collections.abc import Generator

import pytest

from appium.drivers.uiautomator2 import UiAutomator2Driver, UiAutomator2Options
from appium.webdriver.appium_service import AppiumService, AppiumServiceError


def start_and_stop() -> None:
    # --8<-- [start:start]
    service = AppiumService()
    service.start(
        # the arguments of `appium server`; see `appium server --help` for the complete list
        args=['--address', '127.0.0.1', '-p', '4723'],
        timeout_ms=30000,  # how long to wait until the server listens
    )
    try:
        assert service.is_running and service.is_listening
        driver = UiAutomator2Driver('http://127.0.0.1:4723', options=UiAutomator2Options())
        driver.quit()
    finally:
        service.stop()
    # --8<-- [end:start]


# --8<-- [start:fixture]
@pytest.fixture(scope='session')
def appium_service() -> Generator[AppiumService, None, None]:
    service = AppiumService()
    service.start(args=['--address', '127.0.0.1', '-p', '4723'])
    yield service
    service.stop()


# --8<-- [end:fixture]


def options_and_output() -> None:
    # --8<-- [start:options]
    service = AppiumService()
    process = service.start(
        args=['--base-path', '/wd/hub', '--use-plugins=images', '--relaxed-security'],
        env={'ANDROID_HOME': '/path/to/sdk', 'PATH': '/usr/bin:/usr/local/bin'},  # replaces the environment
        stdout=subprocess.DEVNULL,  # PIPE by default, DEVNULL on Windows
        stderr=subprocess.PIPE,
    )
    print(process.pid)
    # --8<-- [end:options]
    service.stop()


def startup_failure() -> None:
    # --8<-- [start:failure]
    service = AppiumService()
    try:
        service.start(args=['--port', '4724'], timeout_ms=10000)
    except AppiumServiceError as error:
        print(error)  # why it did not start, with the server's stderr when it was captured
    # --8<-- [end:failure]
