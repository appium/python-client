"""Samples of docs/getting-started/first-session.md, a session with the core only; the section is included into the page."""

# --8<-- [start:core-only]
from appium import webdriver
from appium.options.common import AppiumOptions
from appium.webdriver.common.appiumby import AppiumBy

options = AppiumOptions().load_capabilities(
    {
        'platformName': 'Android',
        'appium:automationName': 'UiAutomator2',
        'appium:app': '/path/to/test-app.apk',  # launched on start, so the lookups below see its screen
    }
)
driver = webdriver.Remote('http://127.0.0.1:4723', options=options)

driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'Login')
# a strategy of the server driver, which the core has no constant for
driver.find_element(AppiumBy.of('-android predicate string'), "text == 'Login'")
# a command without a method goes through the `mobile:` commands
driver.execute_script('mobile: activateApp', {'appId': 'com.example'})
driver.quit()
# --8<-- [end:core-only]
