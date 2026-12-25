# Plugins

Appium server plugins that the client has a wrapper for. Each is its own distribution, installed with an extra of the core, and is
used by wrapping a driver (or, for the storage plugin, a server address): nothing is registered on the drivers behind your back.

| Plugin | What it gives | Extra | Import package |
|---|---|---|---|
| [Storage](storage.md) | Upload, list and delete files on the server | `storage` | `appium.plugins.storage` |
| [Images](images.md) | Compare images and find elements by image | `images` | `appium.plugins.images` |
| [Execute Driver](execute-driver.md) | Run a script of many commands in one request | `execute-driver` | `appium.plugins.execute_driver` |
| [Flutter](flutter.md) | Drive the Flutter part of an app in a UiAutomator2 or XCUITest session | `flutter` | `appium.plugins.flutter` |
| [Detox XCUITest](detox-xcuitest.md) | Drive an app on an iOS simulator from inside it with Detox | `detox-xcuitest` | `appium.plugins.detox_xcuitest` |

A plugin has to be enabled when the server starts: `appium --use-plugins=storage,images,execute-driver,flutter,detox-xcuitest`. The server side is described
in the [Appium plugin reference](https://appium.io/docs/en/latest/reference/api/plugins/).

For your own plugin, see [Writing a plugin client](../extending/plugin-client.md).
