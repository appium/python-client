# Compatibility

| Appium Python Client | Selenium binding    | Python version |
|----------------------|---------------------|----------------|
| `6.0.0`+             | `4.37.0`+           | 3.10+          |
| `5.1.1` - `5.3.1`    | `4.26.0` - `4.46.0` | 3.9+           |
| `4.5.0` - `5.1.0`    | `4.26.0` - `4.31.0` | 3.9+           |
| `4.3.0` -  `4.4.0`   | `4.26.0` - `4.31.0` | 3.8+           |
| `3.0.0` - `4.2.1`    | `4.12.0` - `4.25.0` | 3.8+           |
| `2.10.0` - `2.11.1`  | `4.1.0` - `4.11.2`  | 3.7+           |
| `2.2.0` - `2.9.0`    | `4.1.0` - `4.9.0`   | 3.7+           |
| `2.0.0` - `2.1.4`    | `4.0.0`             | 3.7+           |
| `1.0.0` - `1.3.0`    | `3.x`               | 3.7+           |
| `0.52` and below     | `3.x`               | 2.7, 3.4 - 3.7 |

The Appium Python Client depends on [Selenium Python binding](https://pypi.org/project/selenium/), thus
the Selenium Python binding update might affect the Appium Python Client behavior.
For example, some changes in the Selenium binding could break the Appium client.

> **Note**
> We strongly recommend you manage dependencies with version management tools such as
> [uv](https://docs.astral.sh/uv/) to keep compatible version combinations.


## Session information on Appium Server 3 and 4

Use `driver.capabilities` for the capabilities returned at session creation.
To query the server again, use `driver.execute(AppiumCommand.GET_CAPABILITIES)['value']` on either version.

On Appium 3, `driver.events` reads timings included in the session details when `appium:eventTimings` is enabled.
On Appium 4, it reads the dedicated events endpoint. On both versions, `driver.get_events()` queries that
endpoint directly and accepts an optional list of event names.
