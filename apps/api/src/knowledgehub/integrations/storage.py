import asyncio
import io
from pathlib import Path

from minio import Minio


class LocalStore:
    def __init__(self, root: Path) -> None:
        self._root = root

    async def put(self, key: str, data: bytes) -> None:
        path = self._root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        await asyncio.to_thread(path.write_bytes, data)

    async def get(self, key: str) -> bytes:
        return await asyncio.to_thread((self._root / key).read_bytes)

    async def remove(self, key: str) -> None:
        (self._root / key).unlink(missing_ok=True)


class MinioStore:
    def __init__(self, endpoint: str, access_key: str, secret_key: str, bucket: str, secure: bool) -> None:
        self._client = Minio(endpoint, access_key=access_key, secret_key=secret_key, secure=secure)
        self._bucket = bucket
        if not self._client.bucket_exists(bucket):
            self._client.make_bucket(bucket)

    async def put(self, key: str, data: bytes) -> None:
        await asyncio.to_thread(self._client.put_object, self._bucket, key, io.BytesIO(data), len(data))

    async def get(self, key: str) -> bytes:
        return await asyncio.to_thread(self._read, key)

    def _read(self, key: str) -> bytes:
        response = self._client.get_object(self._bucket, key)
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    async def remove(self, key: str) -> None:
        await asyncio.to_thread(self._client.remove_object, self._bucket, key)
