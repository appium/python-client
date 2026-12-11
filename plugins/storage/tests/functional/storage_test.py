import pytest

from appium.plugins.storage import StorageClient
from appium_testkit.constants import SERVER_URL_BASE

# reason: green path of the storage plugin (upload, list, delete, reset) against a real server
pytestmark = [pytest.mark.functional, pytest.mark.green_path]


@pytest.fixture
def storage():
    with StorageClient(SERVER_URL_BASE) as client:
        client.reset()
        yield client
        client.reset()


def test_manage_storage_items(storage, tmp_path):
    first = tmp_path / 'first.bin'
    first.write_bytes(b'a' * 200_000)  # more than one upload chunk
    second = tmp_path / 'second.txt'
    second.write_text('hello')
    assert storage.list() == []

    storage.add(first)
    storage.add(second, name='renamed.txt')

    items = {item.name: item for item in storage.list()}
    assert set(items) == {'first.bin', 'renamed.txt'}
    assert items['first.bin'].size == 200_000
    assert storage.delete('first.bin') is True
    assert [item.name for item in storage.list()] == ['renamed.txt']
    storage.reset()
    assert storage.list() == []
