"""Copies the files kept on disk into MinIO, then switches .env to MinIO.

Needs KH_MINIO_ACCESS_KEY and KH_MINIO_SECRET_KEY in .env. The files on disk are left where they are.
"""

import asyncio
import re
import sys
from pathlib import Path

from knowledgehub.app.settings import Settings
from knowledgehub.integrations.storage import MinioStore

ENV_FILE = Path(".env")


async def copy_files(settings: Settings) -> int:
    store = MinioStore(
        settings.minio_endpoint, settings.minio_access_key, settings.minio_secret_key,
        settings.minio_bucket, settings.minio_secure,
    )
    count = 0
    for path in settings.data_dir.rglob("*"):
        if path.is_file():
            await store.put(path.relative_to(settings.data_dir).as_posix(), path.read_bytes())
            count += 1
    return count


def switch_to_minio() -> None:
    text = ENV_FILE.read_text(encoding="utf-8")
    text = re.sub(r"^KH_STORAGE_ADAPTER=.*\n?", "", text, flags=re.MULTILINE)
    ENV_FILE.write_text(text.rstrip("\n") + "\nKH_STORAGE_ADAPTER=minio\n", encoding="utf-8")


def main() -> None:
    settings = Settings()
    if not settings.minio_access_key or not settings.minio_secret_key:
        sys.exit("Thêm KH_MINIO_ACCESS_KEY và KH_MINIO_SECRET_KEY vào .env rồi chạy lại.")
    count = asyncio.run(copy_files(settings))
    switch_to_minio()
    print(f"Đã chép {count} tệp vào bucket '{settings.minio_bucket}'. Hãy khởi động lại API và worker.")


if __name__ == "__main__":
    main()
