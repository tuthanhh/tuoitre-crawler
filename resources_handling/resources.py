from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import requests


@dataclass
class ResourceRecord:
    url: str
    kind: str
    local_path: Optional[Path] = None


@dataclass
class ResourceDownloader:
    def __init__(
        self,
        posts_path: Path | str = Path("data/posts.json"),
        media_root: Path | str = Path("resources"),
        timeout: int = 30,
        session: Optional[requests.Session] = None,
    ) -> None:
        self.posts_path = Path(posts_path)
        self.media_root = Path(media_root)
        self.media_root.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout
        self.session = session or requests.Session()

    def load_posts(self) -> List[Dict]:
        if not self.posts_path.exists():
            raise FileNotFoundError(f"Missing posts file: {self.posts_path}")
        return json.loads(self.posts_path.read_text(encoding="utf-8"))

    def save_posts(self, posts: List[Dict]) -> None:
        self.posts_path.write_text(
            json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def iter_media(self, post: Dict) -> Iterable[ResourceRecord]:
        for block in post.get("content", {}).get("body", []):
            if block.get("type") == "image" and block.get("src"):
                yield ResourceRecord(url=block["src"], kind="images")
        if audio_url := post.get("audio"):
            yield ResourceRecord(url=audio_url, kind="audio")
        if video_url := post.get("video"):
            yield ResourceRecord(url=video_url, kind="videos")

    def hashed_filename(self, url: str) -> str:
        suffix = Path(url.split("?")[0]).suffix or ".bin"
        digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
        return f"{digest}{suffix}"

    def download(self, record: ResourceRecord) -> Optional[Path]:
        target_dir = self.media_root / record.kind
        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / self.hashed_filename(record.url)

        if target_path.exists():
            return target_path

        try:
            with self.session.get(
                record.url, stream=True, timeout=self.timeout
            ) as resp:
                resp.raise_for_status()
                with target_path.open("wb") as fh:
                    shutil.copyfileobj(resp.raw, fh)
            return target_path
        except requests.RequestException as exc:
            print(f"[!] Failed to download {record.url}: {exc}")
            if target_path.exists():
                target_path.unlink(missing_ok=True)
            return None

    def update_post(self, post: Dict, record: ResourceRecord, local_path: Path) -> None:
        if record.kind == "images":
            for block in post.get("content", {}).get("body", []):
                if block.get("type") == "image" and block.get("src") == record.url:
                    block["local_src"] = str(local_path)
        elif record.kind == "audio":
            post["audio_local"] = str(local_path)
        elif record.kind == "videos":
            post["video_local"] = str(local_path)

    def run(self) -> None:
        posts = self.load_posts()
        for post in posts:
            for record in self.iter_media(post):
                local_path = self.download(record)
                if local_path:
                    self.update_post(post, record, local_path)
        self.save_posts(posts)
