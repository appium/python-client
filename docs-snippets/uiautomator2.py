"""Samples of docs/drivers/uiautomator2.md; each section is included into the page."""

from appium.drivers.uiautomator2 import UiAutomator2By, UiAutomator2Driver, UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy


def session() -> None:
    # --8<-- [start:session]
    options = UiAutomator2Options()
    options.device_name = 'Android Emulator'
    options.app = '/path/to/app.apk'
    driver = UiAutomator2Driver('http://127.0.0.1:4723', options=options)
    try:
        driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'login').click()
        print(driver.page_source)
    finally:
        driver.quit()
    # --8<-- [end:session]


def browser() -> None:
    # --8<-- [start:browser]
    options = UiAutomator2Options()
    options.browser_name = 'Chrome'  # no app: the driver automates the browser
    driver = UiAutomator2Driver('http://127.0.0.1:4723', options=options)
    # --8<-- [end:browser]
    driver.quit()


def locators(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:locators]
    driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'login')
    driver.find_element(UiAutomator2By.ANDROID_PREDICATE, "text == 'Log in' AND enabled == true")
    driver.find_element(UiAutomator2By.ANDROID_CLASS_CHAIN, '**/android.widget.Button[2]')
    driver.find_element(AppiumBy.XPATH, '//android.widget.Button[@text="Log in"]')
    # --8<-- [end:locators]


def apps(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:apps]
    driver.install_app('/path/to/app.apk')
    driver.activate_app('com.example.app')
    print(driver.query_app_state('com.example.app'), driver.current_package, driver.current_activity)
    driver.terminate_app('com.example.app')
    driver.remove_app('com.example.app')
    # --8<-- [end:apps]


def files(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:files]
    driver.push_file('/sdcard/Download/data.txt', source_path='/local/data.txt')
    content = driver.pull_file('/sdcard/Download/data.txt')  # Base64
    # --8<-- [end:files]
    print(content)


def keyboard(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:keyboard]
    driver.press_keycode(66)  # ENTER
    if driver.is_keyboard_shown():
        driver.hide_keyboard()
    # --8<-- [end:keyboard]


def mobile_commands(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:mobile]
    # a command without a method in the client goes through execute_script
    driver.execute_script('mobile: shell', {'command': 'echo', 'args': ['hello']})
    driver.execute_script(
        'mobile: scrollGesture', {'left': 100, 'top': 100, 'width': 200, 'height': 200, 'direction': 'down', 'percent': 1.0}
    )
    # --8<-- [end:mobile]


def settings(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:settings]
    driver.update_settings({'waitForIdleTimeout': 100, 'allowInvisibleElements': True})
    print(driver.get_settings())
    # --8<-- [end:settings]
