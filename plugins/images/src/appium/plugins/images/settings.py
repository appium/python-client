#!/usr/bin/env python

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


__all__ = ['ImagesSetting']


class ImagesSetting:
    """Names of the settings of the images plugin, for `driver.update_settings({...})`."""

    IMAGE_MATCH_THRESHOLD = 'imageMatchThreshold'
    IMAGE_MATCH_METHOD = 'imageMatchMethod'
    FIX_IMAGE_FIND_SCREENSHOT_DIMS = 'fixImageFindScreenshotDims'
    FIX_IMAGE_TEMPLATE_SIZE = 'fixImageTemplateSize'
    FIX_IMAGE_TEMPLATE_SCALE = 'fixImageTemplateScale'
    DEFAULT_IMAGE_TEMPLATE_SCALE = 'defaultImageTemplateScale'
    CHECK_FOR_IMAGE_ELEMENT_STALENESS = 'checkForImageElementStaleness'
    AUTO_UPDATE_IMAGE_ELEMENT_POSITION = 'autoUpdateImageElementPosition'
    IMAGE_ELEMENT_TAP_STRATEGY = 'imageElementTapStrategy'
    GET_MATCHED_IMAGE_RESULT = 'getMatchedImageResult'
