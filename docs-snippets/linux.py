"""Samples of docs/drivers/linux.md; each section is included into the page."""

# isort: off
# --8<-- [start:linux_import]
from appium.drivers.linux import LinuxBy, LinuxDriver, LinuxOptions, LinuxSetting

# --8<-- [end:linux_import]
# --8<-- [start:state_import]
from appium.drivers.linux.extensions.applicationstate import ApplicationState

# --8<-- [end:state_import]
# --8<-- [start:appiumby_import]
from appium.webdriver.common.appiumby import AppiumBy
# --8<-- [end:appiumby_import]
# isort: on


def session() -> None:
    # --8<-- [start:session]
    options = LinuxOptions()
    options.app_path = 'gnome-calculator'
    driver = LinuxDriver('http://127.0.0.1:4723', options=options)
    try:
        driver.find_element(AppiumBy.NAME, '7').click()
    finally:
        driver.quit()
    # --8<-- [end:session]


def locators(driver: LinuxDriver) -> None:
    # --8<-- [start:locators]
    driver.find_element(AppiumBy.NAME, '7')
    driver.find_element(LinuxBy.LINUX_PREDICATE, "role == 'button' AND description BEGINSWITH 'Subtract'")
    driver.find_element(LinuxBy.LINUX_CLASS_CHAIN, '**/button[`name == "7"`]')
    # --8<-- [end:locators]


def applications(driver: LinuxDriver) -> None:
    # --8<-- [start:applications]
    driver.launch_app('gnome-text-editor')
    state = driver.query_app_state('gnome-text-editor')
    assert state['state'] != ApplicationState.NOT_RUNNING
    driver.terminate_app('gnome-text-editor')
    # --8<-- [end:applications]


def input_and_screen(driver: LinuxDriver) -> None:
    # --8<-- [start:input_and_screen]
    driver.set_clipboard_text('hello')
    # the wheel turns at the center of the element
    driver.scroll_by(delta_y=200, element=driver.find_element(AppiumBy.NAME, '7'))
    primary = next(display for display in driver.list_displays() if display['primary'])
    shot = driver.get_display_screenshots(primary['id'])[0]['payload']
    png = driver.get_window_screenshot_as_png()
    # --8<-- [end:input_and_screen]
    print(shot, png)


def execute_methods(driver: LinuxDriver) -> None:
    # --8<-- [start:execute_methods]
    driver.execute_script('linux: listDisplays')
    driver.update_settings({LinuxSetting.ELEMENTS_CACHE_OVERFLOW_POLICY: 'truncate'})
    # --8<-- [end:execute_methods]
