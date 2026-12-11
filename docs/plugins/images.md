# Images Plugin

Compares images and finds elements by an image on the screen, with OpenCV on the server. It is the client of the
[Appium images plugin](https://github.com/appium/appium/tree/master/packages/images-plugin).

## At a Glance

| | |
|---|---|
| Distribution | `appium-python-client-images-plugin` (extra `images`) |
| Import package | `appium.plugins.images` |
| Plugin class | [`ImagesPlugin`][appium.plugins.images.plugin.ImagesPlugin] wraps a driver |
| Mixin | [`ImagesMixin`][appium.plugins.images.mixin.ImagesMixin] adds the methods to your own driver class |
| Locators | [`ImagesBy`][appium.plugins.images.by.ImagesBy] (`IMAGE`), [`AppiumBy`][appium.webdriver.common.appiumby.AppiumBy] |
| Settings | [`ImagesSetting`][appium.plugins.images.settings.ImagesSetting] (the names of the plugin settings) |
| Core | `appium-python-client>=7.0.0b0,<8` |

## Installation

```shell
pip install "Appium-Python-Client[images]"
```

On the server side: `appium plugin install images`, and start the server with `--use-plugins=images`.

## Compare Images

Wrap any driver in `ImagesPlugin`. The constructor registers the command on that driver instance; nothing is shared with other drivers.
The images are Base64 strings, or a file path or bytes are encoded for you where the method says so.

```python
--8<-- "images.py:compare"
```

- `get_images_similarity(image1, image2)` returns a `score` (the images must have the same resolution).
- `find_image_occurrence(full_image, partial_image)` finds the partial image in the full one and returns its `rect` and `score`; with
  `multiple=True` it returns a list of matches, with `visualize=True` it adds a visualization.
- `match_images_features(image1, image2)` matches the features of two images (a `count`, the points and the rectangles).

Each takes the options of the plugin as keyword arguments: see the
[image comparison guide](https://github.com/appium/appium/blob/master/packages/images-plugin/docs/image-comparison.md).

## Find Elements by Image

`ImagesBy.IMAGE` finds an element by a template image that is on the screen. The thresholds and the matching method are settings:
`ImagesSetting` has their names.

```python
--8<-- "images.py:find"
```

The settings and the behaviour of the found element (tap strategy, staleness) are in the
[find by image guide](https://github.com/appium/appium/blob/master/packages/images-plugin/docs/find-by-image.md).

## Keep the Old Call Style

In v6 the methods were on every driver. To keep calling them on the driver, mix the plugin into your own driver class:

```python
--8<-- "images.py:mixin"
```

## Requirements and Known Limitations

- The plugin has to be enabled with `--use-plugins=images`; it needs OpenCV on the server, which its installation provides.
- `ImagesPlugin` works with any driver, but finding by image needs a driver that can take screenshots.

!!! note "Coming from v6"
    `match_images_features`, `find_image_occurrence` and `get_images_similarity` are no longer on `webdriver.Remote` and the driver
    classes: use `ImagesPlugin(driver)` or `ImagesMixin`. `AppiumBy.IMAGE` is `ImagesBy.IMAGE`. See [v6 to v7](../migration/v6-to-v7.md).

## See Also

- [Plugins](index.md)
- [Images plugin documentation](https://github.com/appium/appium/tree/master/packages/images-plugin)
