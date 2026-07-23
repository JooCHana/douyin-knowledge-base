from pathlib import Path
import yaml

DEFAULT = {
    "cookie_file": "cookies.txt", "output_dir": "output", "browser_headless": False,
    "collection_url": "https://www.douyin.com/user/self?from_tab_name=main&showTab=favorite_collection",
    "scroll_wait_seconds": 1.5, "max_idle_scrolls": 12, "whisper_model": "large-v3",
    "whisper_device": "cpu", "whisper_compute_type": "int8", "language": "zh",
    "keep_audio": False, "ollama": {"enabled": True, "base_url": "http://127.0.0.1:11434",
    "model": "qwen3:8b", "timeout_seconds": 600},
    "categories": ["干货", "思维", "职场", "技术", "生活", "学习", "营销", "娱乐", "其他"]}

def load(path: Path) -> dict:
    data = DEFAULT.copy()
    if path.exists():
        user = yaml.safe_load(path.read_text("utf-8")) or {}
        data.update(user)
        data["ollama"] = {**DEFAULT["ollama"], **user.get("ollama", {})}
    return data
