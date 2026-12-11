"""Samples of docs/plugins/execute-driver.md; each section is included into the page."""

from appium.drivers.uiautomator2 import UiAutomator2Driver
from appium.plugins.execute_driver import ExecuteDriverPlugin


def run(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:run]
    script = """
        console.warn('warning message');
        const element = await driver.findElement('accessibility id', 'login');
        await driver.elementClick(element.ELEMENT);
        return await driver.getPageSource();
    """
    response = ExecuteDriverPlugin(driver).execute_driver(script, timeout_ms=30000)
    print(response.result)  # what the script returned
    print(response.logs['warn'])  # ['warning message']
    # --8<-- [end:run]
