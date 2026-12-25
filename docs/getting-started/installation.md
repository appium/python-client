# Installation

The core client, `Appium-Python-Client`, contains the WebDriver, options and extension machinery that every Appium session uses. Since v7
the code of each automation driver and plugin is a separate distribution that depends on the core, so you install the core together with
the drivers you use:

```shell
pip install "Appium-Python-Client[uiautomator2]"          # one driver
pip install "Appium-Python-Client[uiautomator2,xcuitest]" # several
pip install "Appium-Python-Client[all]"                   # all of them
```

A driver extra is optional: the core alone can run a session with any Appium driver (generic `webdriver.Remote` and `AppiumOptions`),
see [Core only](first-session.md#core-only-any-appium-driver). The extra adds the typed options, locators and commands of the driver.

| Extra | Distribution | Import package |
| --- | --- | --- |
| `uiautomator2` | `appium-python-client-uiautomator2-driver` | `appium.drivers.uiautomator2` |
| `espresso` | `appium-python-client-espresso-driver` | `appium.drivers.espresso` |
| `xcuitest` | `appium-python-client-xcuitest-driver` | `appium.drivers.xcuitest` |
| `mac2` | `appium-python-client-mac2-driver` | `appium.drivers.mac2` |
| `wincore` | `appium-python-client-wincore-driver` | `appium.drivers.wincore` |
| `linux` | `appium-python-client-linux-driver` | `appium.drivers.linux` |
| `safari` | `appium-python-client-safari-driver` | `appium.drivers.safari` |
| `gecko` | `appium-python-client-gecko-driver` | `appium.drivers.gecko` |
| `chromium` | `appium-python-client-chromium-driver` | `appium.drivers.chromium` |
| `flutter-integration` | `appium-python-client-flutter-integration-driver` | `appium.drivers.flutter_integration` |
| `execute-driver` | `appium-python-client-execute-driver-plugin` | `appium.plugins.execute_driver` |
| `flutter` | `appium-python-client-flutter-plugin` | `appium.plugins.flutter` |
| `detox-xcuitest` | `appium-python-client-detox-xcuitest-plugin` | `appium.plugins.detox_xcuitest` |
| `images` | `appium-python-client-images-plugin` | `appium.plugins.images` |
| `storage` | `appium-python-client-storage-plugin` | `appium.plugins.storage` |

There are three ways to install the core.

1. Install from [PyPi](https://pypi.org), as
['Appium-Python-Client'](https://pypi.org/project/Appium-Python-Client/).

    ```shell
    pip install Appium-Python-Client
    ```

    You can see the history from [here](https://pypi.org/project/Appium-Python-Client/#history)

2. Install from source, via [PyPi](https://pypi.org). From ['Appium-Python-Client'](https://pypi.org/project/Appium-Python-Client/),
download and unarchive the source tarball (Appium-Python-Client-X.X.tar.gz).

    ```shell
    tar -xvf Appium-Python-Client-X.X.tar.gz
    cd Appium-Python-Client-X.X
    pip install .
    ```

3. Install from source via [GitHub](https://github.com/appium/python-client).

    ```shell
    git clone git@github.com:appium/python-client.git
    cd python-client
    pip install .
    ```
