import pytest
from selenium.common.exceptions import WebDriverException

from appium.plugins.execute_driver import ExecuteDriverPlugin
from appium_testkit.fake import fake_driver

# reason: green path of the execute-driver plugin (script result, logs, script errors) on the fake driver
pytestmark = [pytest.mark.functional, pytest.mark.green_path]


@pytest.fixture
def driver():
    driver = fake_driver()
    yield driver
    driver.quit()


def test_batch_returns_elements_results_and_logs(driver):
    script = """
        console.warn('warning message');
        const element = await driver.findElement('xpath', '//MockButton[@id="Button2"]');
        return [element, await driver.getPageSource()];
    """
    response = ExecuteDriverPlugin(driver).execute_driver(script, timeout_ms=30000)

    element, source = response.result
    assert element.id
    assert 'MockButton' in source
    assert response.logs['warn'] == ['warning message']


def test_script_error_is_raised(driver):
    with pytest.raises(WebDriverException, match='boom'):
        ExecuteDriverPlugin(driver).execute_driver("throw new Error('boom');")
