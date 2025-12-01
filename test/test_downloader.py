import io
import json
from pathlib import Path

import pytest

from resources_handling.resources import ResourceDownloader, ResourceRecord
from test.conftest import tested_post


class DummyResponse:
    def __init__(self, payload: bytes) -> None:
        self.raw = io.BytesIO(payload)
        self.status_code = 200

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.raw.close()

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise RuntimeError("HTTP error simulated")


class DummySession:
    def __init__(self, payloads: dict[str, bytes]) -> None:
        self.payloads = payloads
        self.calls: list[str] = []

    def get(self, url: str, stream: bool = True, timeout: int = 30):
        if url not in self.payloads:
            raise RuntimeError(f"Unexpected URL requested: {url}")
        self.calls.append(url)
        return DummyResponse(self.payloads[url])


def test_iter_media_yields_all_types(tmp_path):
    downloader = ResourceDownloader(
        posts_path=tmp_path / "posts.json",
        media_root=tmp_path / "resources",
    )
    post = tested_post

    records = list(downloader.iter_media(post))
    assert [(r.kind, r.url) for r in records] == [
        (
            "images",
            "https://cdn2.tuoitre.vn/thumb_w/730/471584752817336320/2025/11/29/base64-1764397853764166406804.jpeg",
        ),
        (
            "audio",
            "https://tts.mediacdn.vn/2025/11/29/tuoitre-nu-1-20251129133042569.m4a",
        ),
    ]


def test_download_streams_content_and_reuses_existing(tmp_path):
    url = "https://cdn/image.jpg"
    session = DummySession({url: b"binary-data"})
    downloader = ResourceDownloader(
        posts_path=tmp_path / "posts.json",
        media_root=tmp_path / "media",
        session=session,
    )

    record = ResourceRecord(url=url, kind="images")
    first_path = downloader.download(record)
    assert first_path is not None
    assert first_path.read_bytes() == b"binary-data"

    second_path = downloader.download(record)
    assert second_path == first_path
    assert session.calls == [url]


def test_run_updates_posts_with_local_paths(tmp_path):
    posts_path = tmp_path / "posts.json"
    media_root = tmp_path / "resources"
    posts = [tested_post]
    posts_path.write_text(json.dumps(posts), encoding="utf-8")

    session = DummySession(
        {
            "https://cdn2.tuoitre.vn/thumb_w/730/471584752817336320/2025/11/29/base64-1764397853764166406804.jpeg": b"img",
            "https://tts.mediacdn.vn/2025/11/29/tuoitre-nu-1-20251129133042569.m4a": b"audio",
        }
    )

    downloader = ResourceDownloader(
        posts_path=posts_path,
        media_root=media_root,
        session=session,
    )

    downloader.run()

    updated = json.loads(posts_path.read_text(encoding="utf-8"))
    image_local = updated[0]["content"]["body"][0].get("local_src")
    audio_local = updated[0].get("audio_local")

    assert image_local and Path(image_local).exists()
    assert audio_local and Path(audio_local).exists()
    assert sorted(session.calls) == [
        "https://cdn2.tuoitre.vn/thumb_w/730/471584752817336320/2025/11/29/base64-1764397853764166406804.jpeg",
        "https://tts.mediacdn.vn/2025/11/29/tuoitre-nu-1-20251129133042569.m4a",
    ]
