import asyncio, json, time
from pathlib import Path
from playwright.async_api import async_playwright

LOGIN_MARKERS = {"sessionid", "sessionid_ss", "passport_auth_status", "sid_guard"}

async def interactive_login(cookie_path: Path, url: str, log, timeout_seconds: int = 600):
    """打开官方页面让用户本人登录，成功后将浏览器 Cookie 保存到本机。"""
    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch(headless=False)
        except Exception as first_error:
            try:
                browser = await p.chromium.launch(headless=False, channel="msedge")
                log("未发现 Playwright Chromium，已改用系统 Microsoft Edge。")
            except Exception:
                raise RuntimeError("浏览器启动失败。请安装 Microsoft Edge，或运行 python -m playwright install chromium") from first_error
        context = await browser.new_context(locale="zh-CN", viewport={"width": 1440, "height": 1000})
        page = await context.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=120000)
        log("请在浏览器中扫码登录并完成可能出现的验证，窗口不要关闭。")
        deadline = time.monotonic() + timeout_seconds
        stable = 0
        while time.monotonic() < deadline:
            await page.wait_for_timeout(2000)
            cookies = await context.cookies(["https://www.douyin.com"])
            names = {x["name"] for x in cookies}
            if names & LOGIN_MARKERS:
                stable += 1
                if stable >= 2:
                    cookie_path.write_text(json.dumps(cookies, ensure_ascii=False, indent=2), "utf-8")
                    await browser.close()
                    log(f"登录成功，Cookie 已保存：{cookie_path}")
                    return
            else:
                stable = 0
        await browser.close()
        raise TimeoutError("10 分钟内未检测到登录成功，请重新运行。")

def run_login(cookie_path: Path, url: str, log):
    return asyncio.run(interactive_login(cookie_path, url, log))
