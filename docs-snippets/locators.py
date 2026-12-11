"""Samples of docs/guides/locators.md; each section is included into the page."""

from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

from appium.drivers.uiautomator2 import UiAutomator2By, UiAutomator2Driver
from appium.webdriver.common.appiumby import AppiumBy


def standard(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:standard]
    login = driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'login')
    items = driver.find_elements(AppiumBy.CLASS_NAME, 'android.widget.TextView')  # an empty list when nothing matches
    by_xpath = driver.find_element(AppiumBy.XPATH, '//android.widget.Button[@text="Log in"]')
    # --8<-- [end:standard]
    print(login, items, by_xpath)


def inside_an_element(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:scope]
    form = driver.find_element(AppiumBy.ID, 'com.example.app:id/form')
    # the search is limited to the descendants of the element
    field = form.find_element(AppiumBy.CLASS_NAME, 'android.widget.EditText')
    # --8<-- [end:scope]
    print(field)


def driver_strategies(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:driver]
    driver.find_element(UiAutomator2By.ANDROID_PREDICATE, "text == 'Log in' AND enabled == true")
    driver.find_element(UiAutomator2By.ANDROID_CLASS_CHAIN, '**/android.widget.Button[2]')
    # --8<-- [end:driver]


def any_strategy(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:of]
    # a strategy that has no constant: the name is sent as it is
    driver.find_element(AppiumBy.of('-android viewtag'), 'login_tag')
    # --8<-- [end:of]


def wait(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:wait]
    login = WebDriverWait(driver, 10).until(ec.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, 'login')))
    login.click()
    # --8<-- [end:wait]
