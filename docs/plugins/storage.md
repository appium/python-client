# Storage Plugin

Uploads files to the Appium server, so that a test can use an app or a data file that is not on the machine of the server. It is the
client of the [Appium storage plugin](https://github.com/appium/appium/tree/master/packages/storage-plugin).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-storage-plugin` (extra `storage`) |
| Import package | `appium.plugins.storage` |
| Client class | [`StorageClient`][appium.plugins.storage.client.StorageClient] |
| Item class | [`StorageItem`][appium.plugins.storage.item.StorageItem] (`name`, `path`, `size`) |
| Core | `appium-python-client>=7.0.0b0,<8` |
| Needs a session | No |

## Installation

```shell
pip install "Appium-Python-Client[storage]"
```

On the server side: `appium plugin install storage`, and start the server with `--use-plugins=storage`.

## Use

`StorageClient` takes the address of the server (or a client configuration with authentication) and needs no session. It closes its
connection when used as a context manager.

```python
--8<-- "storage.py:manage"
```

To use the server, authentication and timeouts of a running session, create the client from the driver:

```python
--8<-- "storage.py:from-driver"
```

- `add(file, name=None)` streams the file to the plugin over its web sockets and returns when the server confirms the upload. The
  name defaults to the file name; the checksum is sent so that the server can verify the upload. A failed or unconfirmed upload raises
  `WebDriverException`.
- `list()` returns the items as `StorageItem`, `delete(name)` returns whether the item was there, and `reset()` removes everything.
- The routes are tried newest first (under the server base path, at the server root, then the legacy `/storage` prefix); the first
  one that does not answer 404 is remembered.

## Requirements and Known Limitations

- The plugin has to be enabled with `--use-plugins=storage`. Anyone who can reach the server can then upload files: do not enable it
  on a public server without protecting it.
- Uploads use the web sockets of the plugin through `websocket-client`, which Selenium already depends on.

!!! note "Coming from v6"
    The storage plugin is new in v7. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [Plugins](index.md)
- [Storage plugin documentation](https://github.com/appium/appium/tree/master/packages/storage-plugin)
