# Acme: a sample third-party driver client

A minimal driver client and plugin client written the way a third party would write them, on the public extension API only
(`architecture/public-modules.md`). It is the contract test of that API: if a change makes it impossible to write this package
with public modules, the tests here fail. Never published. See `architecture/writing-a-driver-client.md` and `architecture/writing-a-plugin-client.md`.

| File | What it shows |
| --- | --- |
| `options.py` | `AppiumOptions` subclass with one capability mixin |
| `by.py` | a locator class extending `AppiumBy` |
| `extensions.py` | a `mobile:` command method and a command with its own route |
| `driver.py` | the driver class (`WebDriver` first, then the mixins) |
| `logs_plugin.py` | a plugin client: `Plugin(driver)` and a `Mixin` for custom driver classes |
