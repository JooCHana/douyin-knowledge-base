import asyncio, json
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright
from .cookies import load_cookies
from .models import Video

API_KEYS = ("listcollection", "aweme/favorite", "favorite/list", "collection/list")

def _urls(obj):
    if not isinstance(obj, dict): return []
    return list(dict.fromkeys(obj.get("url_list") or obj.get("uri_list") or []))

def parse_aweme(a: dict) -> Video | None:
    aid = str(a.get("aweme_id") or a.get("id") or "")
    if not aid: return None
    desc = (a.get("desc") or a.get("preview_title") or "未命名视频").strip()
    author = a.get("author") or {}
    music = a.get("music") or {}
    video = a.get("video") or {}
    tags = [x.get("hashtag_name", "") for x in a.get("text_extra", []) if x.get("hashtag_name")]
    ts = a.get("create_time")
    pub = datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S") if ts else ""
    return Video(aid, desc[:180], author.get("nickname", "未知作者"),
        author.get("sec_uid") or author.get("uid", ""), pub, "",
        f"https://www.douyin.com/video/{aid}", tags, desc,
        _urls(music.get("play_url") or music.get("play_url_hq") or {}),
        _urls(video.get("play_addr") or video.get("download_addr") or {}), a)

async def collect(cfg: dict, base: Path, log) -> list[Video]:
    cookies = load_cookies(base / cfg["cookie_file"])
    found: dict[str, Video] = {}; responses = 0
    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch(headless=bool(cfg["browser_headless"]))
        except Exception as first_error:
            try:
                browser = await p.chromium.launch(headless=bool(cfg["browser_headless"]), channel="msedge")
                log("未发现 Playwright Chromium，已改用系统 Microsoft Edge。")
            except Exception:
                raise RuntimeError("浏览器启动失败。请安装 Microsoft Edge，或运行 python -m playwright install chromium") from first_error
        context = await browser.new_context(locale="zh-CN", viewport={"width": 1440, "height": 1000})
        await context.add_cookies(cookies)
        page = await context.new_page()
        async def on_response(resp):
            nonlocal responses
            if not any(k in resp.url.lower() for k in API_KEYS): return
            try:
                data = await resp.json(); responses += 1
                (base / "output" / "diagnostics").mkdir(parents=True, exist_ok=True)
                (base / "output" / "diagnostics" / f"favorite_{responses}.json").write_text(json.dumps(data, ensure_ascii=False), "utf-8")
                rows = data.get("aweme_list") or data.get("data", {}).get("aweme_list") or []
                for row in rows:
                    v = parse_aweme(row)
                    if v: found[v.aweme_id] = v
            except Exception: pass
        page.on("response", on_response)
        log("正在打开收藏页；若出现验证，请在浏览器中完成。")
        await page.goto(cfg["collection_url"], wait_until="domcontentloaded", timeout=120000)
        await page.wait_for_timeout(5000)
        idle = 0; last = -1
        while idle < int(cfg["max_idle_scrolls"]):
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(int(float(cfg["scroll_wait_seconds"]) * 1000))
            if len(found) == last: idle += 1
            else: idle = 0; last = len(found); log(f"已发现 {last} 条收藏")
        await browser.close()
    if not found:
        raise RuntimeError("未捕获到收藏数据。请确认 Cookie 有效、收藏页能正常显示，并查看 output/diagnostics。")
    return list(found.values())

def run_collect(cfg, base, log): return asyncio.run(collect(cfg, base, log))
