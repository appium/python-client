# Detox XCUITest Plugin

Drives an app on an iOS **simulator** from inside its own process with [Detox](https://github.com/wix/Detox). It is the client of the
[Appium Detox XCUITest plugin](https://github.com/appium/appium-ios/tree/main/packages/detox-plugin), which adds a `DETOX` context to
XCUITest sessions: in it, element commands are served by Detox, which waits for the app to be idle. The `NATIVE_APP` context keeps
using XCUITest.

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-detox-xcuitest-plugin` (extra `detox-xcuitest`) |
| Import package | `appium.plugins.detox_xcuitest` |
| Plugin class | [`DetoxXcuitestPlugin`][appium.plugins.detox_xcuitest.plugin.DetoxXcuitestPlugin], the mixin is [`DetoxXcuitestMixin`][appium.plugins.detox_xcuitest.mixin.DetoxXcuitestMixin] |
| Capability | [`DetoxOption`][appium.plugins.detox_xcuitest.options.DetoxOption] and [`DetoxConfig`][appium.plugins.detox_xcuitest.options.DetoxConfig] (`appium:detox`) |
| Locators | [`DetoxBy`][appium.plugins.detox_xcuitest.by.DetoxBy] |
| Needs a session | Yes: XCUITest on a simulator, with `appium:detox` |

## Installation

```shell
pip install "Appium-Python-Client[xcuitest,detox-xcuitest]"
```

The plugin client needs only the core; `xcuitest` adds the driver client that the samples below use.

On the server side (Appium 4): `appium plugin install --source=npm @appium/detox-xcuitest-plugin`, and start the server with
`--use-plugins=detox-xcuitest`.

The samples below use these imports:

```python
--8<-- "detox_xcuitest.py:imports"
```

## Start a Session

The plugin does nothing until the session opts in with `appium:detox`. `DetoxOption` adds it to the XCUITest options class as the
`detox` property: `True`, or a [`DetoxConfig`][appium.plugins.detox_xcuitest.options.DetoxConfig].

```python
--8<-- "detox_xcuitest.py:session"
```

Without the mixin, set the capability on any options class:

```python
--8<-- "detox_xcuitest.py:config"
```

| `DetoxConfig` field | Capability option | Default |
|---|---|---|
| `connect_timeout` | `connectTimeout` (ms) | `30000` |
| `port` | `port` | a free port |
| `max_timer_wait` | `syncSettings.maxTimerWait` (ms) | Detox's |
| `blacklist_urls` | `syncSettings.blacklistURLs` | none |
| `sync_disabled` | `syncSettings.disabled` | `False` |

## Find and Use Elements

In the `DETOX` context the usual element commands work: click, send keys, clear, text, attributes, rect and screenshot.

```python
--8<-- "detox_xcuitest.py:elements"
```

| Locator | Matches |
|---|---|
| `AppiumBy.ACCESSIBILITY_ID`, `AppiumBy.ID` | the `testID` or `accessibilityIdentifier` |
| `AppiumBy.NAME` | the accessibility label |
| `AppiumBy.CLASS_NAME` | the native class, such as `UIButton` (not `XCUIElementTypeButton`) |
| `DetoxBy.PREDICATE` | a [subset of NSPredicate](https://github.com/appium/appium-ios/blob/main/packages/detox-plugin/docs/elements.md#predicate) |
| `AppiumBy.XPATH` | the Detox view hierarchy, which `driver.page_source` returns |

Other strategies fail. Element ids of one context are not valid in the other.

## Gestures

`DetoxXcuitestPlugin` wraps the driver of the session and has a method for every `mobile: detox*` command. All of them work only in
the `DETOX` context.

```python
--8<-- "detox_xcuitest.py:gestures"
```

| Group | Methods |
|---|---|
| Scrolling and swiping | `detox_swipe`, `detox_scroll`, `detox_scroll_to` |
| Taps and presses | `detox_tap`, `detox_multi_tap`, `detox_long_press`, `detox_long_press_and_drag` |
| Pinching | `detox_pinch`, `detox_pinch_with_angle` |
| Text input | `detox_replace_text`, `detox_tap_key` |
| Controls | `detox_adjust_slider`, `detox_set_picker_column`, `detox_set_date_picker` |
| The app | `detox_status`, `detox_reload_react_native` |

Use the mixin to have the methods on your own driver class:

```python
--8<-- "detox_xcuitest.py:mixin"
```

## Requirements and Known Limitations

- Simulators only: Detox has no real device support, and the session fails to start on a real device.
- Detox does not wait for what XCUITest does (screenshots, W3C actions, alerts, `mobile:` commands of the driver). See
  [W3C support](https://github.com/appium/appium-ios/blob/main/packages/detox-plugin/docs/w3c-support.md).
- An element is matched again on every command, so find it again after the screen changes. See
  [Elements](https://github.com/appium/appium-ios/blob/main/packages/detox-plugin/docs/elements.md).

## See Also

- [Plugins](index.md)
- [XCUITest driver](../drivers/xcuitest.md), the host driver
- [Detox XCUITest plugin documentation](https://github.com/appium/appium-ios/tree/main/packages/detox-plugin)
