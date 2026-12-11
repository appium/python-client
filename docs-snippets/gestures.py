"""Samples of docs/guides/gestures.md; each section is included into the page."""

from selenium.webdriver import ActionChains
from selenium.webdriver.common.actions import interaction
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput

from appium.drivers.uiautomator2 import UiAutomator2Driver
from appium.drivers.xcuitest import XCUITestDriver
from appium.webdriver.common.appiumby import AppiumBy


def w3c_swipe(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:w3c]
    actions = ActionChains(driver)
    # the default pointer is a mouse: use a touch pointer for a finger
    actions.w3c_actions = ActionBuilder(driver, mouse=PointerInput(interaction.POINTER_TOUCH, 'touch'))
    actions.w3c_actions.pointer_action.move_to_location(500, 1500)
    actions.w3c_actions.pointer_action.pointer_down()
    actions.w3c_actions.pointer_action.pause(0.2)
    actions.w3c_actions.pointer_action.move_to_location(500, 500)
    actions.w3c_actions.pointer_action.release()
    actions.perform()
    # --8<-- [end:w3c]


def w3c_element(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:w3c-element]
    element = driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'item')
    ActionChains(driver).click_and_hold(element).pause(1).release().perform()  # a long press
    # --8<-- [end:w3c-element]


def uiautomator2(driver: UiAutomator2Driver) -> None:
    # --8<-- [start:uiautomator2]
    element = driver.find_element(AppiumBy.ID, 'com.example.app:id/list')
    driver.execute_script('mobile: scrollGesture', {'elementId': element.id, 'direction': 'down', 'percent': 1.0})
    driver.execute_script('mobile: swipeGesture', {'elementId': element.id, 'direction': 'left', 'percent': 0.75})
    driver.execute_script('mobile: clickGesture', {'x': 200, 'y': 300})
    driver.execute_script('mobile: longClickGesture', {'elementId': element.id, 'duration': 1000})
    driver.execute_script('mobile: dragGesture', {'elementId': element.id, 'endX': 600, 'endY': 800})
    # --8<-- [end:uiautomator2]


def xcuitest(driver: XCUITestDriver) -> None:
    # --8<-- [start:xcuitest]
    element = driver.find_element(AppiumBy.ACCESSIBILITY_ID, 'list')
    driver.execute_script('mobile: swipe', {'elementId': element.id, 'direction': 'up'})
    driver.execute_script('mobile: scroll', {'elementId': element.id, 'direction': 'down'})
    driver.execute_script('mobile: tap', {'x': 100, 'y': 200})
    driver.execute_script('mobile: touchAndHold', {'elementId': element.id, 'duration': 1.0})
    driver.execute_script(
        'mobile: dragFromToForDuration', {'duration': 1.0, 'fromX': 100, 'fromY': 500, 'toX': 100, 'toY': 100}
    )
    # --8<-- [end:xcuitest]
