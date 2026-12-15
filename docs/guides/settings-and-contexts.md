# Settings and Contexts

## Settings

Capabilities are fixed when the session starts. **Settings** are values of the server and of the driver that you can read and change
while the session runs, for example how long the driver waits for the app to be idle.

```python
--8<-- "settings_contexts.py:settings"
```

- `get_settings()` returns a dictionary with every setting of the session, `update_settings(settings)` changes the ones you give and
  returns the driver, so calls chain.
- The settings are the ones of the driver in use. Each server driver lists its own: for example the
  [UiAutomator2 settings](https://appium.github.io/appium-uiautomator2-driver/latest/reference/settings/) and the
  [Espresso settings](https://appium.github.io/appium-espresso-driver/latest/reference/settings/).
- A plugin can add settings: [`ImagesSetting`][appium.plugins.images.settings.ImagesSetting] has the names of the ones of the
  [images plugin](../plugins/images.md), so that you do not type them.
- A setting changes for the rest of the session, not for the next command only. Set it back when the test is done with it.

## Contexts

A mobile app can be native views and web views at the same time. Appium calls each of them a **context**: `NATIVE_APP` and one
`WEBVIEW_...` per web view (a browser tab or a view in the app). The commands go to the current context: element lookups and page
commands of a web context are the W3C ones for a web page, those of the native context are the ones of the driver.

```python
--8<-- "settings_contexts.py:contexts"
```

- `driver.contexts` lists the available contexts and `driver.current_context` (also `driver.context`) is the current one.
- `driver.switch_to.context(name)` switches. `None` switches back to the native context, the same as `'NATIVE_APP'`.
- A web view appears when the app has loaded it, so wait for it (a loop over `driver.contexts` with a timeout) before you switch.
- What the web contexts need (a chromedriver for Android, a debuggable web view, an inspectable page on iOS) is in the documentation of
  the server driver; the [Android guide](https://appium.github.io/appium-uiautomator2-driver/latest/) and the
  [XCUITest guide](https://appium.github.io/appium-xcuitest-driver/latest/) have it.

## See Also

- [Finding elements](../guides/locators.md), [Events and logs](../guides/events-and-logs.md)
- [`update_settings`][appium.webdriver.extensions.settings.Settings.update_settings] and
  [`switch_to`][appium.webdriver.switch_to.AppiumSwitchTo] in the API reference
