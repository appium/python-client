# Flutter Plugin

Drives the Flutter part of an app in a normal UiAutomator2 or XCUITest session. It is the client of the [Appium Flutter plugin](https://github.com/appium/appium-flutter-driver/tree/main/plugin), which adds a `FLUTTER` context to the session: in it, `flutter:` scripts and Flutter finders are served by the Flutter driver extension of the app, and everything else goes to the host driver. One session drives the native and the Flutter parts of the app.

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-flutter-plugin` (extra `flutter`) |
| Import package | `appium.plugins.flutter` |
| Plugin class | [`FlutterPlugin`][appium.plugins.flutter.plugin.FlutterPlugin], the mixin is [`FlutterMixin`][appium.plugins.flutter.mixin.FlutterMixin] |
| Capability | [`FlutterOption`][appium.plugins.flutter.options.FlutterOption] and [`FlutterConfig`][appium.plugins.flutter.options.FlutterConfig] (`appium:flutter`) |
| Finders | [`FlutterFinder`][appium.plugins.flutter.finder.FlutterFinder] |
| Needs a session | Yes: UiAutomator2 (Android) or XCUITest (iOS), with `appium:flutter` |

## Installation

```shell
pip install "Appium-Python-Client[flutter]"
```

On the server side: `appium plugin install --source=npm @appium/flutter-plugin`, and start the server with `--use-plugins=flutter`. The app is a debug or profile build that calls `enableFlutterDriverExtension()` before `runApp()`.

## Start a Session

The plugin does nothing until the session opts in with `appium:flutter`. `FlutterOption` adds it to the options class of the host driver as the `flutter` property: `True`, or a [`FlutterConfig`][appium.plugins.flutter.options.FlutterConfig] for the plugin options.

```python
--8<-- "flutter.py:session"
```

Without the mixin, set the capability on any options class; `FlutterConfig.to_dict()` leaves the unset fields out:

```python
--8<-- "flutter.py:config"
```

| `FlutterConfig` field | Capability option | Default |
|---|---|---|
| `vm_service_port` | `vmServicePort` | a free port per session |
| `vm_service_url` | `vmServiceUrl` (cannot be combined with the port) | |
| `connect_timeout` | `connectTimeout` (ms) | `60000` |
| `isolate_id` | `isolateId` | the isolate that has `ext.flutter.driver` |
| `app_id` | `appId` | the app id of the host driver |
| `initial_context` | `initialContext`: `FlutterContext.FLUTTER` or `NATIVE_APP` | `FLUTTER` |
| `adb_port`, `remote_adb_host` | `adbPort`, `remoteAdbHost` (Android only) | the host's |

## Commands

`FlutterPlugin` wraps the driver of the session and has a method for every `flutter:` script of the plugin. A finder is the base64 id that [`FlutterFinder`][appium.plugins.flutter.finder.FlutterFinder] builds (the ids of the `Appium-Flutter-Finder` package are the same), or a `WebElement`. There is no find call: [`flutter_element`][appium.plugins.flutter.finder.flutter_element] (or `FlutterPlugin.element`) makes the element of a finder, which has `click`, `text`, `send_keys` and `clear`.

```python
--8<-- "flutter.py:commands"
```

| Group | Methods |
|---|---|
| Waiting and assertions | `wait_for`, `wait_for_absent`, `wait_for_tappable`, `check_condition`, `assert_visible`, `assert_not_visible`, `assert_tappable`, `wait_for_condition`, `wait_until_no_transient_callbacks`, `wait_for_first_frame`, `set_frame_sync` |
| Gestures and text | `click_element`, `long_tap`, `enter_text`, `set_text_entry_emulation`, `send_text_input_action` |
| Scrolling | `scroll_by`, `scroll_into_view`, `scroll_until_visible`, `scroll_until_tappable` |
| Geometry and diagnostics | `get_center`, `get_top_left`, `get_top_right`, `get_bottom_left`, `get_bottom_right`, `get_offset`, `get_layer_tree`, `get_render_tree`, `get_widget_diagnostics`, `get_render_object_diagnostics`, `set_semantics`, `get_semantics_id` |
| VM and session | `check_health`, `get_vm_service_url`, `get_vm_info`, `get_isolate`, `set_isolate_id`, `clear_timeline`, `force_gc`, `connect_observatory_ws_url` |
| Application extensions | `request_data`, `get_text_with_command_extension`, `drag_and_drop_with_command_extension`, `custom_command_extension` |

`execute_flutter(name, *args)` runs any other `flutter:<name>` script. Timeouts are in milliseconds. The methods that return a "reply" give the `{isError, response}` of the driver extension as it is, also when it reports a failure. The scripts, their arguments and defaults are described in the [plugin documentation](https://github.com/appium/appium-flutter-driver/blob/main/plugin/docs/commands.md).

Use the mixin to have the methods on your own driver class:

```python
--8<-- "flutter.py:mixin"
```

## Contexts

The session starts in the `FLUTTER` context (`FlutterConfig(initial_context=FlutterContext.NATIVE_APP)` changes that). `flutter:` scripts and finders fail outside of it, and the commands of the host driver (page source, native elements, device actions) work in `NATIVE_APP`:

```python
--8<-- "flutter.py:contexts"
```

## Requirements and Known Limitations

- UiAutomator2 and XCUITest only; Flutter web, macOS and Windows apps need the [Flutter Integration driver](../drivers/flutter-integration.md) or the Flutter driver. Real iOS devices need a RemoteXPC tunnel and a profile build: see the [plugin documentation](https://github.com/appium/appium-flutter-driver/blob/main/plugin/docs/capabilities.md#real-ios-devices).
- The app is built with Flutter 3.10 or later; `send_text_input_action` needs Flutter 3.19.
- Elements are W3C elements only: the legacy `{ELEMENT: ...}` form is rejected by the plugin, and the client sends the W3C form.
- `FlutterMixin` methods are named so that they do not shadow the commands of the drivers (`scroll_by`, not `scroll`).

!!! note "Coming from the Flutter driver"
    On Android and iOS the plugin is an alternative to the Flutter driver (`appium:automationName: 'Flutter'`). Start the session with the automation name of the host driver (`UiAutomator2` or `XCUITest`) and add `appium:flutter`; the `flutter:` scripts stay the same. See the [migration guide of the plugin](https://github.com/appium/appium-flutter-driver/blob/main/plugin/docs/migration.md).

## See Also

- [Plugins](index.md)
- [UiAutomator2 driver](../drivers/uiautomator2.md), [XCUITest driver](../drivers/xcuitest.md), the host drivers
- [Flutter plugin documentation](https://github.com/appium/appium-flutter-driver/tree/main/plugin)
