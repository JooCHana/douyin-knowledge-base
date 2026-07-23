from pathlib import Path
import httpx
from yt_dlp import YoutubeDL

def download_audio(video, target: Path, cookie_file: Path) -> Path:
    target.parent.mkdir(parents=True, exist_ok=True)
    headers={"Referer":"https://www.douyin.com/","User-Agent":"Mozilla/5.0"}
    for url in video.audio_urls:
        try:
            with httpx.stream("GET", url, headers=headers, follow_redirects=True, timeout=90) as r:
                r.raise_for_status()
                with target.open("wb") as f:
                    for chunk in r.iter_bytes(): f.write(chunk)
            if target.stat().st_size > 1024: return target
        except Exception: target.unlink(missing_ok=True)
    # Whisper/av 能直接读取平台原始音频容器，避免强制依赖系统 FFmpeg。
    opts={"format":"bestaudio/best","outtmpl":str(target.with_suffix(".%(ext)s")),"quiet":True,"noplaylist":True,
          "cookiefile":str(cookie_file)}
    with YoutubeDL(opts) as ydl: ydl.download([video.url])
    candidates=list(target.parent.glob(target.stem+".*"))
    if not candidates: raise RuntimeError("音频下载失败")
    return max(candidates,key=lambda p:p.stat().st_size)
