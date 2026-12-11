import random

import pytest

from appium.plugins.images import ImagesPlugin
from appium_testkit.fake import fake_driver, png

# reason: green path of the images plugin (image comparison commands) on the fake driver
pytestmark = [pytest.mark.functional, pytest.mark.green_path]


def _pattern(x: int, y: int) -> int:
    return 255 if (x // 8 + y // 8) % 2 else (x * 3 + y) % 90


def _inverted(x: int, y: int) -> int:
    return 255 - _pattern(x, y)


FULL = png(96, 96, _pattern)
INVERTED = png(96, 96, _inverted)
PART = png(48, 48, lambda x, y: _pattern(x + 16, y + 16))


@pytest.fixture
def images():
    driver = fake_driver()
    yield ImagesPlugin(driver)
    driver.quit()


def test_similarity_of_the_same_and_different_images(images):
    assert images.get_images_similarity(FULL, FULL)['score'] == pytest.approx(1.0)
    assert images.get_images_similarity(FULL, INVERTED)['score'] < 0.5


def test_find_the_occurrence_of_an_image(images):
    rect = images.find_image_occurrence(FULL, PART)['rect']

    assert (rect['x'], rect['y'], rect['width'], rect['height']) == (16, 16, 48, 48)


def test_match_the_features_of_an_image(images):
    noise = random.Random(7)
    pixels = [[noise.randrange(256) for _ in range(160)] for _ in range(160)]
    full = png(160, 160, lambda x, y: pixels[y][x])
    part = png(80, 80, lambda x, y: pixels[y + 30][x + 30])

    result = images.match_images_features(full, part)

    assert result['count'] > 0
