"""Samples of docs/plugins/images.md; each section is included into the page."""

from appium.drivers.uiautomator2 import UiAutomator2Driver
from appium.plugins.images import ImagesBy, ImagesMixin, ImagesPlugin, ImagesSetting


def compare(driver: UiAutomator2Driver, image1: str, image2: str, template: str) -> None:
    # --8<-- [start:compare]
    images = ImagesPlugin(driver)  # registers the command on this driver
    print(images.get_images_similarity(image1, image2)['score'])
    print(images.find_image_occurrence(image1, template))  # the rect and the score of the match
    print(images.match_images_features(image1, image2)['count'])
    # --8<-- [end:compare]


def find_by_image(driver: UiAutomator2Driver, template_base64: str) -> None:
    # --8<-- [start:find]
    ImagesPlugin(driver)
    driver.update_settings({ImagesSetting.IMAGE_MATCH_THRESHOLD: 0.8})
    driver.find_element(ImagesBy.IMAGE, template_base64).click()
    # --8<-- [end:find]


# --8<-- [start:mixin]
class MyDriver(UiAutomator2Driver, ImagesMixin):
    pass


# --8<-- [end:mixin]
