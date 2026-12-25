# Finding Elements

`driver.find_element(by, value)` returns the first element that matches and raises `NoSuchElementException` when there is none;
`find_elements` returns a list, empty when nothing matches. Both exist on the driver (search the whole page or screen) and on an element
(search its descendants). The strategy `by` is a string: the locators of [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy], the
strategies of the driver's own `*By` class, or any name you give with `AppiumBy.of`.

```python
--8<-- "locators.py:standard"
```

## Standard Locators

[`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] extends Selenium's `By`, so the W3C strategies work on every driver, and it adds
the one that every mobile driver has.

| Locator | Strategy | What it matches |
|---|---|---|
| `AppiumBy.ACCESSIBILITY_ID` | `accessibility id` | The accessibility id (the content description on Android, the accessibility identifier on iOS). The most stable choice when the app sets it |
| `AppiumBy.ID` | `id` | The resource id on Android, the name on iOS, depending on the driver |
| `AppiumBy.CLASS_NAME` | `class name` | The class or element type: `android.widget.Button`, `XCUIElementTypeButton` |
| `AppiumBy.NAME` | `name` | The name of the element, where the driver supports it |
| `AppiumBy.XPATH` | `xpath` | An XPath over the page source. The slowest; use it when nothing else fits |
| `AppiumBy.CSS_SELECTOR`, `LINK_TEXT`, `PARTIAL_LINK_TEXT`, `TAG_NAME` | the W3C ones | For web contexts and the browser drivers |

The client sends the strategy and the value to the server as they are. Selenium's own converter, which turns `By.ID`, `By.NAME` and
`By.CLASS_NAME` into CSS selectors, is switched off, because Appium drivers define what these strategies mean.

## Strategies of a Driver

Platform strategies are on the driver's own class, which extends `AppiumBy`: `UiAutomator2By`, `EspressoBy`, `XCUITestBy`, `Mac2By`, `LinuxBy`,
`WincoreBy` and `FlutterBy`, and `ImagesBy` for the images plugin. The constants and what they take are on the page of each
[driver](../drivers/index.md). Their names do not change from the platform: `UiAutomator2By.ACCESSIBILITY_ID` and
`UiAutomator2By.XPATH` work too.

```python
--8<-- "locators.py:driver"
```

A strategy that has no constant, for example one that a newer server driver added, goes through `AppiumBy.of`, which only checks that
the name is a non-empty string:

```python
--8<-- "locators.py:of"
```

## Inside an Element

An element has the same two methods and limits the search to its descendants:

```python
--8<-- "locators.py:scope"
```

## Wait for an Element

A lookup does not wait: it fails when the element is not there yet. Use Selenium's explicit waits, which work with any locator:

```python
--8<-- "locators.py:wait"
```

## Tips

- Prefer `ACCESSIBILITY_ID`, then the strategies that the driver implements natively (the predicate and class chain of Android and iOS),
  then `XPATH`. A long XPath over a big page is the usual reason for a slow test.
- `print_page_source_on_find_failure` (an option of every driver) prints the page source when a lookup fails, which shows what the
  locator should have been.
- To add a strategy to your own driver client, see [Writing a driver client](../extending/driver-client.md).

## See Also

- [Drivers](../drivers/index.md): the strategies of each one
- [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] in the API reference
