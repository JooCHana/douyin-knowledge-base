from dataclasses import dataclass, field, asdict
from typing import Any

@dataclass
class Video:
    aweme_id: str
    title: str
    author: str = "未知作者"
    author_id: str = ""
    publish_time: str = ""
    collect_time: str = ""
    url: str = ""
    tags: list[str] = field(default_factory=list)
    description: str = ""
    audio_urls: list[str] = field(default_factory=list)
    video_urls: list[str] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    def as_dict(self):
        d = asdict(self); d.pop("raw", None); return d

