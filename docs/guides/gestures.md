# Gestures

There are two ways to touch the screen: the W3C Actions API, which every driver supports and Selenium builds for you, and the
`mobile:` gesture commands of the driver, which are one call and know about the platform.

## W3C Actions

`ActionChains` and `ActionBuilder` are Selenium's. The default pointer is a mouse; a finger is a touch pointer:

```python
--8<-- "gestures.py:w3c"
```

For a gesture on an element, the chain methods take it:

```python
--8<-- "gestures.py:w3c-element"
```

- Behaviour differs between drivers and pointer types. For example, UiAutomator2 handles the touch and the mouse pointer differently in
  the UiAutomator framework, so if a gesture does nothing with one, try the other (`interaction.POINTER_MOUSE`).
- See the [Selenium actions documentation](https://www.selenium.dev/documentation/webdriver/actions_api/) for the other inputs (keys, wheel).

## `mobile:` Gesture Commands

A gesture command takes the element or the area and the direction, and the driver performs it with the best primitive of the platform.
They go through `execute_script`, with the name `mobile: <command>` and a dictionary of arguments.

### UiAutomator2

```python
--8<-- "gestures.py:uiautomator2"
```

`percent` is the fraction of the element or area to scroll or swipe; the area is an `elementId` or `left`, `top`, `width` and `height`.
`mobile: scrollGesture` without an area scrolls the first scrollable element. All commands and their arguments are in the
[execute methods reference](https://appium.github.io/appium-uiautomator2-driver/latest/reference/execute-methods/) of the server driver.

### XCUITest

```python
--8<-- "gestures.py:xcuitest"
```

`mobile: swipe` and `mobile: scroll` work on an element or, without `elementId`, on the application. `mobile: scrollToElement` scrolls
until an element is visible. All commands and their arguments are in the
[execute methods reference](https://appium.github.io/appium-xcuitest-driver/latest/reference/execute-methods/) of the server driver.

Other drivers have their own commands: the Espresso, Mac2 (`macos: ...`), WinCore (`windows: ...`) and Linux (`linux: ...`) ones are in
the reference of their server driver, linked from the [driver pages](../drivers/index.md).

## The Action Helpers Are Deprecated

`scroll`, `drag_and_drop`, `tap`, `swipe` and `flick` on the driver (`ActionHelpers`) are deprecated and emit a warning. They built W3C
actions with defaults that behave differently on different drivers. Replace them with W3C actions or a gesture command:

| Deprecated | Use |
|---|---|
| `driver.swipe(x1, y1, x2, y2, duration)` | W3C touch actions as above, or `mobile: swipeGesture` / `mobile: swipe` |
| `driver.scroll(origin, destination)` | `mobile: scrollGesture` / `mobile: scroll`, or W3C touch actions between the two elements |
| `driver.drag_and_drop(origin, destination)` | `mobile: dragGesture` / `mobile: dragFromToForDuration` |
| `driver.tap(positions, duration)` | `mobile: clickGesture` / `mobile: tap`, or W3C touch actions |
| `driver.flick(x1, y1, x2, y2)` | `mobile: flingGesture` (Android) or `mobile: swipe` (iOS) |

`MultiAction` and `TouchAction` were removed in v4: see the [older migration guides](../migration/older.md).

## See Also

- [Finding elements](locators.md)
- [UiAutomator2 driver](../drivers/uiautomator2.md), [XCUITest driver](../drivers/xcuitest.md)
