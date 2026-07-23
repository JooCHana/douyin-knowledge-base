from pathlib import Path
from http.cookiejar import MozillaCookieJar

def load_cookies(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"Cookie 文件不存在：{path}")
    text = path.read_text("utf-8-sig").strip()
    if text.startswith("["):
        import json
        rows = json.loads(text)
        return [{"name": x["name"], "value": x["value"], "domain": x.get("domain", ".douyin.com"),
                 "path": x.get("path", "/"), "secure": x.get("secure", True),
                 **({"expires": float(x["expirationDate"])} if x.get("expirationDate") else {})} for x in rows]
    if "\t" in text and ("# Netscape" in text or text.startswith(".")):
        jar = MozillaCookieJar(str(path)); jar.load(ignore_discard=True, ignore_expires=True)
        return [{"name": c.name, "value": c.value, "domain": c.domain, "path": c.path,
                 "secure": c.secure, **({"expires": float(c.expires)} if c.expires else {})} for c in jar]
    pairs = []
    for part in text.replace("\n", ";").split(";"):
        if "=" in part:
            k, v = part.strip().split("=", 1)
            if k: pairs.append({"name": k, "value": v, "domain": ".douyin.com", "path": "/", "secure": True})
    if not pairs: raise ValueError("无法识别 Cookie 格式，请使用 Header、Netscape 或 JSON 格式")
    return pairs

