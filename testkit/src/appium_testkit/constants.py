import os

SERVER_URL_BASE = f'http://{os.getenv("APPIUM_TEST_SERVER_HOST", "127.0.0.1")}:{os.getenv("APPIUM_TEST_SERVER_PORT", "4723")}'

ANDROID_APIDEMOS_APK_URL = (
    'https://github.com/appium/appium-android/releases/download/android-apidemos@6.1.2/ApiDemos-debug.apk'
)

__all__ = ['ANDROID_APIDEMOS_APK_URL', 'SERVER_URL_BASE']
