import json, re, httpx

def raw_text(segments): return "\n".join(x["text"] for x in segments)

def fallback(video, transcript, categories):
    category="娱乐" if any(x in video.title for x in ["搞笑","剧情","音乐","舞蹈"]) else "其他"
    return {"clean_text":transcript,"knowledge_points":[],"quotes":[],"scenarios":"待人工补充",
            "category":category if category in categories else "其他","tags":video.tags,"content_type":"轻量"}

def organize(video, segments, cfg):
    transcript=raw_text(segments); ocfg=cfg["ollama"]
    if not ocfg.get("enabled"): return fallback(video,transcript,cfg["categories"])
    schema='{"clean_text":"分段整理正文","knowledge_points":["3-10条"],"quotes":["金句"],"scenarios":"适用场景与价值","category":"一个分类","tags":["标签"],"content_type":"深度或轻量"}'
    prompt=f"""你是严谨的中文知识编辑。只能依据输入，不得编造。原始逐字稿必须由程序原样保留，你负责去口头禅、纠错和结构化。干货内容深度整理，娱乐内容轻量整理。分类只能选：{','.join(cfg['categories'])}。只输出合法 JSON，结构：{schema}\n标题：{video.title}\n作者：{video.author}\n逐字稿：\n{transcript}"""
    try:
        with httpx.Client(timeout=float(ocfg["timeout_seconds"])) as c:
            r=c.post(ocfg["base_url"].rstrip("/")+"/api/generate",json={"model":ocfg["model"],"prompt":prompt,"stream":False,"format":"json"})
            r.raise_for_status(); text=r.json()["response"]
        data=json.loads(text)
        if data.get("category") not in cfg["categories"]: data["category"]="其他"
        for key in ("knowledge_points","quotes","tags"):
            if not isinstance(data.get(key),list): data[key]=[]
        return data
    except Exception:
        return fallback(video,transcript,cfg["categories"])
